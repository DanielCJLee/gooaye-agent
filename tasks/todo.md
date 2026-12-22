# 2026-09-24 更新缺少的股癌集數

## 驗收條件
- 比對官方最新集數、第三方逐字稿與本地 EP1–EP693，補齊來源完整的缺集。
- 成功取得的集數同步冷封存、雙層筆記與索引；來源未齊全則明確記錄。
- 正式發布 Manifest 與主題連結驗證通過。

## 計畫
- [x] 檢查現有資料與基線驗證（693 集、1393 artifacts、0 defects）。
- [x] 查核即時上游與缺集：YouTube / SoundOn 均有 EP694–EP699，archive 最大集數為 693。
- [x] 無可取得的新集數；EP694–EP699 全部 archive pending，未執行重新發布。
- [x] 更新 README 與冷封存追蹤狀態；Manifest、主題連結與全集連續性驗證通過。

## 風險與回復
- 低風險資料更新；沿用三方來源對齊與交易式 publish，不強制覆寫既有來源。
- 上游缺逐字稿時保留現有完整發布，不以摘要冒充逐字稿。

## 環境與工作筆記
- Python 3；上游 YouTube RSS、SoundOn RSS、whatmkreallysaid.com。
- tasks/lessons.md 原不存在；工作區起始乾淨。
- download --latest 只針對最新一集，不會回補全部缺集。

## 結果
- `download --latest` 回報 `EP699 is not present in the archive index`，未寫入 snapshot。
- 本地逐字稿、導航筆記與深度筆記均完整涵蓋 EP1–EP693。
- 更新 README.md 與 transcripts/README.md 的官方進度、缺集範圍和逐集補齊指令。
- `doctor` 全數通過；`verify`：693 集、1393 artifacts、0 defects；`topics --audit`：4 份、0 defects。
- 沒有程式碼變更；未跑單元測試，以資料完整性與發布驗證為準。
- 後續：第三方逐字稿釋出後重試缺集下載，再執行 publish。

# 2026-09-24 直接轉錄 EP694–EP699（使用者追加授權）
- [x] 取得六集官方 SoundOn 音訊（YouTube 媒體端回傳 403），用本機 Whisper 轉錄。
- [x] 加入明確 ASR 來源、模型與音訊雜湊，保留時間戳及原始辨識結果。
- [x] 匯入六集、同步封存、校對章節快取並交易式發布。
- [x] 驗證音訊時長與辨識覆蓋、來源完整性、測試、Manifest 與主題連結。

工作筆記：六集音訊合計約 5 小時；ASR JSON 時間戳涵蓋全段。官方 RSS metadata 日期與片長與下載音訊吻合。開場業配截點逐集人工定位，只影響筆記摘錄；冷封存保留全稿。
驗收：EP1–EP699 完整；EP694–699 明確標示機器轉錄且未逐字人工校對，不冒稱第三方逐字稿。
風險：ASR 專有名詞可能誤辨；保留原始結果供回查。既有 snapshot 不強制覆寫，正式發布沿用交易式替換。

## 最終結果
- EP694–EP699 來自官方 SoundOn RSS 音訊，MLX Whisper large-v3-turbo 轉錄；`.work/asr-transcripts/` 留存原始分段、模型版本與雜湊，`transcripts/` 保留六集完整轉錄與未人工校對標示。
- 六集共 48 章；目前正式發布 EP1–EP699、5,376 章、約 550.5 小時，1405 個 Manifest artifacts。
- `python3 -m pytest .work/ -q`：285 passed、2 skipped。
- `python3 .work/cli.py verify --output-dir gooaye-youtube-notes`：699 episodes、4 topics、0 defects；`topics --audit` 與六集 `audit` 均 0 defects；`doctor` 通過。
- 冷封存、導航與深度筆記均連續 EP1–EP699；六集 ASR 時間戳涵蓋音訊首尾，快照來源 URL 可跨裝置使用。
- 聽寫與專有名詞未經逐句人工校音；精確引言應回聽官方音訊。

# 2026-09-26 上傳最新版本至 GitHub
- 驗收：EP1–EP699 與 ASR 來源程式、證據及文件提交至 origin/main，遠端 commit 與本地一致。
- [x] 確認變更、遠端與分支；fetch origin。
- [x] 執行測試、發布驗證與主題審計。
- [x] 檢查提交檔案（獨立審查無阻擋問題）。
- [x] commit 並 push；核對遠端。
- 風險與回復：沿用既有發布結果；若需回復，以 revert 本次 commit 處理，不改寫歷史。

驗證結果：pytest 285 passed / 2 skipped；verify 699 episodes / 1405 artifacts / 0 defects；topics --audit 0 defects；doctor 通過；git diff --check 與新增檔案 secret-pattern scan 通過。

上傳結果：版本提交 `26348ee` 已推送至 origin/main，git ls-remote 與本地 HEAD 一致。

# 2026-09-26 清理未完成 GitHub issues

## 驗收條件
- 核對所有 open issues 與 open PR；已完成者須以 main 上的實作與驗證證據結案，缺項則補齊。
- 遠端 issue 狀態與實際完成情況一致。

## 計畫
- [x] 盤點：open issues #1–#6；無 open PR，main 與 origin/main 一致。
- [x] 逐項核對安裝器、標題品質引擎、CLI、技能路由、客觀檢索與心態健檢。
- [x] 執行 pytest、doctor、audit、Publication verify 與隔離合成驗證。
- [x] 完成必要修正並關閉已驗收 issues。
- [x] 記錄結果、提交並同步 GitHub。

## 風險與環境
- 低風險；現有正式發布不重建，合成驗證使用隔離 temporary preview。
- Python 3、pytest、gh；issue #4 的 689 集屬原始範圍，目前已擴展至 699 集。
- 如有程式修正以 revert 回復；誤關 issue 可 reopen。

## 驗證結果
- pytest：285 passed、2 skipped（live upstream 須 GOOAYE_LIVE_CONTRACT=1；跨檔案系統契約須 /mnt/c/）。
- doctor 通過；audit 699 集、5376 章、0 defects；verify 1405 artifacts、0 defects；topics 4 份、0 defects。
- 4 workers 隔離 synthesize 成功產生 1398 份雙層筆記；首次驗證錯誤要求 Preview 產生索引，已依既有測試修正驗收方式並記錄 lessons。
- 隔離 publish + verify 通過，699 集、4 topics、1405 artifacts，全集索引與 README 存在。
- 技能 description 縮至 25 o200k / 27 cl100k tokens；修復 EP0690.md 引用，兩模式共用風險邊界；skill validator、引用存在性、獨立 diff review 通過。
- #1/#2/#4 原有實作已在 main；#3/#5 補齊文件驗收缺項；#6 既有協定符合全部驗收條件。

結案結果：#1–#6 均附驗收證據並以 completed 關閉；GitHub open issues 與 open PR 均為空。修正提交 `10078b9` 已推送 origin/main。

# 2026-09-26 更新 EP700
- 驗收：EP1–EP700 來源、冷封存、雙層筆記與正式索引完整；Manifest 與主題審計通過，ASR 明確標示未人工校對。
- [x] 查核官方 metadata 與第三方逐字稿；官方皆有 EP700，第三方尚缺。
- [x] 官方音訊 ASR 完成：2040 segments，涵蓋 0–2999.48 秒，實際音訊 3000.48 秒。
- [x] 匯入來源與冷封存；廣告截點 segment 54（94.62 秒），8 章 preview 已檢視，標題/觀點快取品質通過。
- [x] 交易式發布 700 集 / 5384 章 / 1407 artifacts；同步 README、CONTEXT 與技能收錄範圍。
- [x] 驗證資料完整性、品質、pytest 與 diff。
- 風險：ASR 誤聽；保留原始時間段證據。正式發布失敗保留舊版本；可從 Git 恢復既有發布檔案。
- 環境：.venv Python、MLX Whisper、ffmpeg；既有模型本機快取。


## EP700 更新結果
- EP700（2026-09-26，50:01）已加入來源 snapshot、冷封存、導航與深度筆記；4 份主題指南及索引由 publish 同批重建。
- 官方 RSS 標準 URL 曾回傳舊快取；加入 refresh query 後取得 EP700 YouTube identity，與 SoundOn 日期/集數對齊。第三方 archive 尚未收錄本集。
- 本機 MLX Whisper 轉錄，保留模型版本、音訊/ASR SHA-256、2040 個時間段及未人工校對標示；廣告截點只影響筆記抽取，全稿封存不裁切。
- pytest：285 passed、2 skipped（live upstream 與跨檔案系統環境契約）；verify：700 episodes、1407 artifacts、0 defects；EP700 audit：8 chapters、0 defects；topics audit：4 guides、0 defects；doctor 通過。
- 來源與冷封存/雙層筆記皆連續 EP1–EP700，EP700 snapshot 驗證通過；獨立審查無阻擋；git diff --check 通過。
- 無程式碼變更；未提交或推送 Git。ASR 尚未逐句人工校音，章節仍受既有摘錄分段限制。

# 2026-09-26 上傳 EP700 至 GitHub
- 驗收：EP700 來源、ASR 證據、冷封存、正式發布及文件提交至 origin/main；遠端 commit 與本地一致。
- [x] 檢查變更範圍、分支與遠端；fetch origin。
- [x] 確認驗證與提交檔案：verify 700 集 / 1407 artifacts / 0 defects、topics audit 0 defects、diff check 與8份新增檔案 secret-pattern/size scan 通過；沿用本次更新已通過的 pytest 285 passed / 2 skipped。
- [x] EP700 更新提交 `d000cc8` 已 push 至 origin/main；git ls-remote 與本地 HEAD 一致，工作區乾淨。
- 風險與回復：低風險資料更新，原始音訊不提交；以 revert 回復，不改寫歷史。

# 2026-10-08 更新 EP701–EP703
- 驗收：EP1–EP703 來源、冷封存、雙層筆記與正式索引完整；Manifest 與主題審計通過，ASR 明確標示未人工校對。
- [x] 查核官方 metadata 與第三方逐字稿：SoundOn / YouTube 皆至 EP703（2026-10-07），第三方 archive 至 EP702。
- [x] EP701/EP702 以 `download --episode` 取得第三方來源 snapshot 並同步冷封存；YouTube ID 與官方 feed 一致。
- [x] EP703 官方音訊 ASR：2143 segments，涵蓋 0–3042.4 秒，實際音訊 3043.58 秒；廣告截點 segment 44（101.2 秒）。
- [x] 標題/觀點快取：EP701–EP703 依每章前兩則核心摘錄人工撰寫，HeadingQualityEngine / TakeawayQualityEngine 逐章通過。
- [x] 交易式發布 703 集 / 5406 章 / 1413 artifacts；同步 README、CONTEXT 與技能收錄範圍。
- [x] 驗證：pytest 285 passed、2 skipped；verify 0 defects；audit 703 集 0 defects；topics audit 4 guides 0 defects；doctor 通過；git diff --check 通過。
- 備註：Whisper 在 EP703 尾端靜音處產生幻覺句（「请不吝点赞 订阅 转发 打赏支持明镜与点点栏目」，3043.4–3073.4 秒，超出音訊長度），已自 ASR JSON 移除並記錄於 `postprocessing` 欄位。
- 無程式碼變更；尚未提交或推送 Git。

# 2026-12-22 更新 EP712–EP724
- 驗收：EP1–EP724 來源、冷封存、雙層筆記與正式索引完整；Manifest 與主題審計通過，ASR 明確標示未人工校對；提交並推送至 origin/main。
- [x] 查核官方 metadata 與第三方逐字稿：SoundOn / YouTube 皆至 EP724（2026-12-19），第三方 archive 仍停在 EP711。
- [x] 13 集官方音訊 ASR（faster-whisper large-v3-turbo，CPU）；音訊長度與官方片長相符，無重複句、低信心分段或尾端幻覺。
- [x] 補回視窗交界漏掉的語音（`fill_gaps`），補字後依新摘錄重核標題。
- [x] 標題/觀點快取：由 AI 代理依每章入選摘錄逐章撰寫（未經真人複核），HeadingQualityEngine / TakeawayQualityEngine 逐章通過。
- [x] 交易式發布 724 集 / 5,573 章 / 1,455 artifacts；同步 README、CONTEXT 與技能收錄範圍。
- [x] 驗證：pytest 297 passed、2 skipped；verify 0 defects；audit 724 集 0 defects；topics audit 4 guides 0 defects；doctor 通過；git diff --check 通過；原有 711 集雙層筆記無變動。
- 風險與回復：ASR 專有名詞與數字可能誤聽，尚未逐句人工校音；以 revert 回復，不改寫歷史。
