#!/usr/bin/env python3
"""Transcribe local episode audio with Whisper; retain timed ASR evidence.

Engines: `mlx-whisper` (Apple silicon) or `faster-whisper` (CPU/CUDA). Requires the
chosen optional package, ffmpeg, and a model already in the Hugging Face cache.
Does not publish or import snapshots.
"""
import argparse
import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

INITIAL_PROMPT = '以下是台灣 Podcast 股癌的繁體中文逐字稿，包含投資與生活話題。'
SAMPLE_RATE = 16000
# faster-whisper can drop speech between windows; re-run gaps this long that are audible.
GAP_SECONDS = 1.5
GAP_MIN_RMS = 0.05
DEFAULT_MODELS = {
    'mlx-whisper': 'mlx-community/whisper-large-v3-turbo',
    'faster-whisper': 'mobiuslabsgmbh/faster-whisper-large-v3-turbo',
}


def mlx_transcriber(model_path, workers, threads):
    import mlx_whisper

    def transcribe(audio):
        return mlx_whisper.transcribe(
            str(audio), path_or_hf_repo=model_path, language='zh', task='transcribe',
            verbose=None, temperature=0.0, condition_on_previous_text=False,
            initial_prompt=INITIAL_PROMPT,
        )
    return transcribe


def faster_whisper_transcriber(model_path, workers, threads):
    import numpy
    from faster_whisper import WhisperModel
    model = WhisperModel(model_path, device='auto', compute_type='int8',
                         cpu_threads=threads, num_workers=workers)

    def decode(audio):
        return numpy.frombuffer(subprocess.check_output([
            'ffmpeg', '-v', 'error', '-i', str(audio),
            '-f', 'f32le', '-ac', '1', '-ar', str(SAMPLE_RATE), '-',
        ]), numpy.float32)

    def fill_gaps(rows, waveform):
        """Re-transcribe audible spans that Whisper skipped at a window boundary."""
        filled, previous_end, spans = [], 0.0, []
        for row in rows:
            start, end = previous_end, row['start']
            clip = waveform[int(start * SAMPLE_RATE):int(end * SAMPLE_RATE)]
            if end - start >= GAP_SECONDS and float(numpy.sqrt((clip ** 2).mean())) >= GAP_MIN_RMS:
                segments, _ = model.transcribe(
                    clip, language='zh', task='transcribe', beam_size=1, temperature=0.0,
                    condition_on_previous_text=False,
                )
                recovered = []
                for segment in segments:
                    if segment.no_speech_prob > 0.6 or segment.avg_logprob < -1 or not segment.text.strip():
                        continue
                    extra = asdict(segment)
                    extra.pop('words', None)
                    extra.update(start=round(start + segment.start, 2),
                                 end=round(min(start + segment.end, end), 2), gap_filled=True)
                    if extra['end'] > extra['start']:
                        recovered.append(extra)
                if recovered:
                    filled.extend(recovered)
                    spans.append(f'{start:.1f}-{end:.1f}s')
            filled.append(row)
            previous_end = max(previous_end, row['end'])
        for index, row in enumerate(filled):
            row['id'] = index
        return filled, spans

    def transcribe(audio):
        waveform = decode(audio)
        # Higher temperatures are only retried for windows that fail Whisper's own
        # repetition/log-probability checks; each segment records the one used.
        segments, info = model.transcribe(
            waveform, language='zh', task='transcribe', beam_size=1,
            temperature=[0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
            condition_on_previous_text=False, initial_prompt=INITIAL_PROMPT,
        )
        rows = []
        for segment in segments:
            row = asdict(segment)
            row.pop('words', None)
            rows.append(row)
        return finish({'segments': rows, 'language': info.language}, waveform)

    def finish(result, waveform):
        result['segments'], spans = fill_gaps(result['segments'], waveform)
        result['text'] = ''.join(row['text'] for row in result['segments'])
        if spans:
            result['postprocessing'] = 're-transcribed skipped spans: ' + ', '.join(spans)
        return result

    transcribe.repair = lambda audio, result: finish(result, decode(audio))
    return transcribe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('audio', type=Path, nargs='+')
    parser.add_argument('--engine', choices=sorted(DEFAULT_MODELS), default='mlx-whisper')
    parser.add_argument('--model', help='Hugging Face repository; defaults to the engine model')
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=1, help='parallel episodes (faster-whisper only)')
    parser.add_argument('--threads', type=int, default=4, help='CPU threads per worker (faster-whisper only)')
    args = parser.parse_args()
    if args.engine == 'mlx-whisper' and args.workers != 1:
        parser.error('--workers requires --engine faster-whisper')
    model_name = args.model or DEFAULT_MODELS[args.engine]
    from huggingface_hub import snapshot_download
    model_path = snapshot_download(model_name, local_files_only=True)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    build = mlx_transcriber if args.engine == 'mlx-whisper' else faster_whisper_transcriber
    transcribe = build(model_path, args.workers, args.threads)

    def process(audio):
        destination = args.output_dir / (audio.stem + '.json')
        digest = hashlib.sha256(audio.read_bytes()).hexdigest()
        if destination.exists():
            prior = json.loads(destination.read_text())
            if prior['audio_sha256'] != digest or prior['model'] != model_name:
                raise ValueError(f'Existing ASR evidence conflicts: {destination}')
            print(f'{audio.stem}: verified existing ASR result', flush=True)
            return
        duration = float(subprocess.check_output([
            'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
            '-of', 'default=noprint_wrappers=1:nokey=1', str(audio),
        ]))
        print(f'{audio.stem}: transcribing {duration:.1f} seconds', flush=True)
        result = transcribe(audio)
        if not result['segments'] or len(result['text'].encode()) < 1000:
            raise ValueError(f'Incomplete ASR output: {audio}')
        result.update(engine=args.engine, model=model_name,
                      model_revision=Path(model_path).name, audio_sha256=digest,
                      audio_duration_seconds=duration,
                      transcribed_at=datetime.now(timezone.utc).isoformat(),
                      review_status='machine_transcribed_not_manually_verified')
        temporary = destination.with_suffix('.json.tmp')
        temporary.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
        temporary.rename(destination)
        print(f'{audio.stem}: saved {len(result["segments"])} segments to {destination}', flush=True)

    with ThreadPoolExecutor(args.workers) as pool:
        list(pool.map(process, args.audio))


if __name__ == '__main__':
    main()
