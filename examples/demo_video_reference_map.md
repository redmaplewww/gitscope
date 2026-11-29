# 🗺️ 开源参考全景作战地图：自动识别长视频/播客中的静音气口与口误废话，智能粗剪并生成词级精准对齐的动态高亮字幕

> **会话 ID**：`demo_vid` · **探索轮次**：2 轮 · **收敛状态**：Round 2 marginal gain 13.2% (new=7, total=53)
> **完整性审计**：共触达 **870** 个独立仓库，硬红线剔除空壳/模板/投毒 **21** 个，主从大模型 100% 审阅 **849** 个，精选高价值参考 **53** 个。

## 一、 🎯 全貌直接对标池（Direct Peers）

| 仓库 | 状态 / 协议 / 排雷标 | 捕获通道 & 防漏来源 | 核心参考价值 | 本地检出 |
| :--- | :--- | :--- | :--- | :--- |
| **[zhouxiaoka/autoclip](https://github.com/zhouxiaoka/autoclip)** | ★18359 · Python · MIT · 2026-11 | 定位为开源 OpusClip 长视频切片工具，由双 awesome 列表命中 (`awesome_list`) | 本地优先播客/访谈自动切片、字幕生成与 Tauri/FastAPI 桌面全栈工程参考 | — |
| **[WyattBlue/auto-editor](https://github.com/WyattBlue/auto-editor)** | ★6211 · Nim · Unlicense · 2026-11 | Nim 编写的老牌 CLI 标杆，简介仅写 'Effort free video editing!' 几乎不含静音/气口关键词（由 awesome 列表与社区评测双路命中） (`awesome_list, host_search_web`) | 静音/运动检测粗剪与 NLE 工程导出（Premiere/Resolve/FCP XML/EDL）的行业黄金参考 | — |
| **[wassgha/rescript](https://github.com/wassgha/rescript)** | ★1142 · TypeScript · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | 品牌代号 rescript 且无标准 SPDX 协议标签 (`gh_repo_direct`) | 成熟的开源 Electron/Web 文本驱动音视频编辑器，含时间轴联动与本地转写 | — |
| **[fxl1209739475-fxl/ai-xunjian](https://github.com/fxl1209739475-fxl/ai-xunjian)** | ★44 · TypeScript · MIT · 2026-08 | 拼音命名 ai-xunjian（AI 驯剪），纯英文搜索几乎搜不到，由中文社区 search_web 穿透命中 (`host_search_web`) | 专为中文口播打造的 ASR 转写 + 剪气口 + retake 废话清理 + 语义动效初剪 + 可视化时间轴定剪闭环 | — |
| **[SinanTang/poddie](https://github.com/SinanTang/poddie)** | ★22 · TypeScript · GPL-3.0 · 2026-10 · [⚖️GPL-3.0强传染协议] | 22 星代号 poddie，仅通过 Hacker News 讨论外链捕获 (`hn_story`) | Electron + wavesurfer.js + Whisper 本地优先播客/视频文本剪辑与字幕生成桌面端 | — |
| **[grafup/Tribe-Video-Cleaner](https://github.com/grafup/Tribe-Video-Cleaner)** | ★13 · TypeScript · NoLicense · 2026-04 · [⚠️无开源协议·仅限借鉴思路] | 13 星无开源协议仓库 (`gh_repo_direct, gh_repo_subtask`) | 自动识别并移除填充词、长静音与口误重录（double takes），审阅转录稿即一键导出 | — |
| **[kwakseongjae/dawn-cut](https://github.com/kwakseongjae/dawn-cut)** | ★13 · TypeScript · MIT · 2026-07 | 13 星且面向韩语/本地 AI 视频的代号仓 dawn-cut (`gh_repo_subtask`) | Electron + sidecar-ffmpeg/stt/llm 架构参考：支持文本剪辑、自动去静音与一键样式字幕包 | — |
| **[MarioRodrigues10/shorts](https://github.com/MarioRodrigues10/shorts)** | ★9 · JavaScript · MIT · 2026-11 | 9 星且仓库名仅为泛化词 shorts，淹没在常规搜索中，由长尾分片 1 子智能体扫读捞出 (`gh_repo_subtask`) | 全链路本地粗剪神器：含专属 breaths.py（气口/呼吸声/静音/重录 retake 检测）、文本剪辑、词级动态字幕与达芬奇集成 | [本地已检出](file:///C:/Users/zzg/.gemini/antigravity/brain/3ee51773-3195-42c3-ae5b-33fa948e21fe/scratch/live_demo/repos/MarioRodrigues10__shorts) |
| **[AndreaGiulianini/tightcut](https://github.com/AndreaGiulianini/tightcut)** | ★8 · Python · MIT · 2026-05 | 8 星单文件小工具，靠社区评测贴穿透发现 (`host_search_web`) | 单文件 tightcut.py 极简清晰实现本地 faster-whisper + FFmpeg 局部智能重编码去静音与口癖 | — |
| **[itsnotaboutthecell/toaster](https://github.com/itsnotaboutthecell/toaster)** | ★7 · Rust · MIT · 2026-04 | 仅 7 星且用无关生活词 toaster 命名，靠子任务语义查询捞出 (`gh_repo_subtask`) | Rust + Tauri 本地优先文本驱动音视频剪辑器，像改 Word 文档一样删词即剪视频 | — |
| **[ucsandman/Magnetic](https://github.com/ucsandman/Magnetic)** | ★4 · TypeScript · MIT · 2026-11 | 仅 4 星品牌词命名 Magnetic (`gh_repo_subtask`) | Electron + React 磁性时间轴桌面剪辑器，集成文本剪辑、静音切除与智能局部重编码（smart-render） | — |
| **[trsdn/autocut](https://github.com/trsdn/autocut)** | ★3 · Python · MIT · 2026-10 | 3 星新仓，通过社区讨论贴外链穿透捕获 (`host_search_web`) | 结合 Whisper/Parakeet 词级时间戳自动删静音与填充词，支持可选 LLM 去冗余段及 EBU R128 广播级响度均衡 | — |
| **[rastian/perfect-cut](https://github.com/rastian/perfect-cut)** | ★2 · Python · NOASSERTION · 2026-04 · [⚠️无开源协议·仅限借鉴思路] | 仅 2 星且无标准协议，藏在长尾分片 4 中被捞出 (`gh_repo_direct`) | FastAPI + Electron 初剪工作流：结合 faster-whisper/mlx-whisper 与 librosa 自动切除静音、口癖与废片 | — |
| **[ArjandenHartog/flits](https://github.com/ArjandenHartog/flits)** | ★1 · Rust · MIT · 2026-10 | 仅 1 星且为抽象代号命名 flits，通过 crates.io 反向寻仓穿透捕获 (`pkg_crates`) | 纯 Rust + wgpu 高速视频/播客渲染器：支持 JSON 场景编排、Whisper 转写、动态字幕与静音自动切除 | — |
| **[Necromancervbh/unsaid](https://github.com/Necromancervbh/unsaid)** | ★1 · Python · MIT · 2026-10 | 仅 1 星代号命名 unsaid，藏在长尾分片 2 中被子智能体救回 (`gh_repo_subtask`) | MIT 开源 Python 本地文本剪辑 CLI（faster-whisper + PyAV），一条命令完成去口癖、删气口与动态字幕 | — |

## 二、 🧩 按目标子任务拆解的参考矩阵

### 子任务 `st1`：静音气口与语音活动检测智能粗剪（VAD & Silence Removal）
> 检测音视频中的静音片段、停顿气口并无损/重编码快速裁剪拼接

| 角色 | 仓库 | 状态 / 排雷标 | 重点路径 / 本地检出 | 具体参考价值 & 捕获来源 |
| :--- | :--- | :--- | :--- | :--- |
| 🧩 局部模块 | **[MahmoudAshraf97/whisper-diarization](https://github.com/MahmoudAshraf97/whisper-diarization)** | ★5676 · Jupyter Notebook · BSD-2-Clause · 2026-08 | — | 组合 Demucs 人声分离 + faster-whisper + ctc-forced-aligner 词级对齐 + NeMo 说话人分离与标点恢复的硬核替代方案 — *来源：5.6k 星，仅在二跳由 m-bain 作者立项调研期 Star 回溯捕获！* (`snowball_author_stars`) |
| 🧩 局部模块 | **[absadiki/subsai](https://github.com/absadiki/subsai)** | ★1683 · Python · GPL-3.0 · 2026-04 · [⚖️GPL-3.0强传染协议] | — | 将 Whisper 家族、Silero VAD、ffsubsync 与 pysubs2 串成完整插件化字幕流水线的工程范例 — *来源：由 pysubs2+whisper 与 faster-whisper+silero-vad 双代码指纹共振捕获* (`awesome_list, gh_code_fingerprint`) |
| 🧩 局部模块 | **[Magerko/SilenceCutter](https://github.com/Magerko/SilenceCutter)** | ★17 · Python · MIT · 2026-07 | `loudness.py` | 基于 faster-whisper 精准裁切句首尾死气与词间长停顿，并附带响度检测（loudness.py）与敏感词消音 — *来源：17 星桌面小工具，由长尾分片 1 捞出* (`gh_repo_direct`) |
| 🧩 局部模块 | **[sashminea/auto-editor-gui](https://github.com/sashminea/auto-editor-gui)** | ★16 · Nim · Unlicense · 2026-11 | — | 为老牌 CLI 工具 auto-editor 补齐了 Electron 可视化媒体分析与粗剪界面 — *来源：16 星社区魔改 Fork，由 auto-editor 活跃 Fork 滚雪球捕获* (`snowball_active_fork`) |
| 🧩 局部模块 | **[helloooideeeeea/RealTimeCutVADCXXLibrary](https://github.com/helloooideeeeea/RealTimeCutVADCXXLibrary)** | ★14 · C++ · NoLicense · 2026-02 · [⚠️无开源协议·仅限借鉴思路] | `RealTimeCutVADCXXLibrary/` | C++ 实现 Silero VAD (ONNX Runtime) + WebRTC 音频处理的高精度人声边界切分算法 — *来源：14 星无协议 C++ 跨界语音切分库，通过跨界同构查询捕获* (`gh_repo_cross`) |
| 🧩 局部模块 | **[hali0515/VoxWeave](https://github.com/hali0515/VoxWeave)** | ★3 · Python · MIT · 2026-11 | — | 人声分离 + Silero VAD 跳过背景音乐/歌曲防 Whisper 幻觉 + 强制对齐，适合含 BGM 的播客/视频 — *来源：3 星动漫字幕垂类项目，由长尾分片 1 捞出* (`gh_repo_subtask`) |
| 🧩 局部模块 | **[ourarash/VidCleanser](https://github.com/ourarash/VidCleanser)** | ★0 · Python · NoLicense · 2025-05 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | — | 将静音（silence_remover）、口癖（filler_remover）与咳嗽杂音（cough_remover）解耦为三套独立处理器 — *来源：0 星无协议冷门仓，由长尾分片 1 捞出* (`gh_repo_subtask`) |
| 🧩 局部模块 | **[Rimon4jb22/Auto-Cut-and-Polishing-Tool](https://github.com/Rimon4jb22/Auto-Cut-and-Polishing-Tool)** | ★0 · Python · NoLicense · 2026-10 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | — | 将 Silero VAD 静音切除与 ClearVoice MossFormer2 降噪、VoiceFixer 去混响串成播客精修流水线 — *来源：0 星无协议冷门仓，由长尾分片 2 捞出* (`gh_repo_subtask`) |
| 🧩 局部模块 | **[shawwnn/silence-cutter](https://github.com/shawwnn/silence-cutter)** | ★0 · TypeScript · NoLicense · 2026-11 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | `cut_builder.py`, `concat_builder.py`, `filter_graph_exporter.py` | 清晰拆分无损切点构建（cut_builder）、拼接（concat_builder）与 FFmpeg 滤镜图导出模块 — *来源：0 星无协议仓库，常规搜索零曝光，由长尾分片 4 捞出* (`gh_repo_direct`) |
| 🧩 局部模块 | **[vishnuverse/speech-segmenter](https://github.com/vishnuverse/speech-segmenter)** | ★0 · Python · MIT · 2026-08 · [🌱0星冷门] | `app.py`, `exporters.py` | 最新 Silero VAD v6 静音裁剪、人声片段切分与时间戳导出简洁实现 — *来源：0 星新仓，命中 Silero VAD 子任务查询* (`gh_repo_subtask`) |
| 🔄 跨界同构 | **[mifi/lossless-cut](https://github.com/mifi/lossless-cut)** | ★46526 · TypeScript · GPL-2.0 · 2026-11 · [⚖️GPL-2.0强传染协议] | — | 业界最成熟的 FFmpeg silencedetect 检测与关键帧无损切片/EDL 导出架构参考 — *来源：定位为通用无损视频切割器，自动静音切分功能隐藏在高级特性中* (`awesome_list`) |
| 🔄 跨界同构 | **[smacke/ffsubsync](https://github.com/smacke/ffsubsync)** | ★7971 · Python · MIT · 2026-07 | — | VAD + FFT 互相关算法将字幕精确对齐到人声波形，适合粗剪后二次校对字幕漂移 — *来源：定位为字幕漂移校正工具，由长尾分片 4 跨界召回* (`awesome_list`) |
| 🧱 现成积木 | **[pyannote/pyannote-audio](https://github.com/pyannote/pyannote-audio)** | ★10849 · Jupyter Notebook · MIT · 2026-11 | — | 提供神经网络级 VAD 语音活动检测与多人播客说话人切分组件 — *来源：定位为说话人分离框架，由 whisperX README 引用链二跳捕获* (`snowball_readme_link`) |
| 🧱 现成积木 | **[snakers4/silero-vad](https://github.com/snakers4/silero-vad)** | ★10792 · Python · MIT · 2026-11 | — | MIT 开源工业级轻量人声活动检测（VAD）底座模型，几乎所有高质量静音/气口粗剪器的首选核心 — *来源：二跳由 m-bain 作者立项窗 Star 与 whisperX README 链接双重滚雪球捕获* (`snowball_author_stars, snowball_readme_link`) |
| 🧱 现成积木 | **[ufal/whisper_streaming](https://github.com/ufal/whisper_streaming)** | ★3680 · Python · MIT · 2025-11 | `silero_vad_iterator.py` | 内置高质量 silero_vad_iterator.py 长音频流式 VAD 状态机切分实现 — *来源：定位为流式 ASR 学术项目，由长尾分片 1 发现其独立 VAD 模块* (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[FluidInference/FluidAudio](https://github.com/FluidInference/FluidAudio)** | ★3341 · Swift · Apache-2.0 · 2026-11 | — | macOS/iOS 端侧 CoreML 高速 ASR + VAD + 说话人分离底座，适合苹果生态原生桌面客户端参考 — *来源：3.3k 星 Swift/CoreML 原生音频引擎，由 trsdn/autocut README 致谢区二跳捕获* (`snowball_readme_related`) |
| 🧱 现成积木 | **[warith-harchaoui/audio-helper-rs](https://github.com/warith-harchaoui/audio-helper-rs)** | ★0 · Rust · BSD-3-Clause · 2026-11 · [🌱0星冷门] | — | 含静音检测、切分拼接及「房间底噪合成（room-tone synthesis）」，可解决粗剪切口发干突兀痛点 — *来源：0 星 Rust crate，仅靠 crates.io 反向寻仓捕获* (`pkg_crates`) |

### 子任务 `st2`：口误/废话/文本驱动剪辑（Transcript & Filler Word Editing）
> 基于转录文本自动删除口误、重复句、填充词或按文本选段剪辑视频

| 角色 | 仓库 | 状态 / 排雷标 | 重点路径 / 本地检出 | 具体参考价值 & 捕获来源 |
| :--- | :--- | :--- | :--- | :--- |
| 🧩 局部模块 | **[Magerko/SilenceCutter](https://github.com/Magerko/SilenceCutter)** | ★17 · Python · MIT · 2026-07 | `loudness.py` | 基于 faster-whisper 精准裁切句首尾死气与词间长停顿，并附带响度检测（loudness.py）与敏感词消音 — *来源：17 星桌面小工具，由长尾分片 1 捞出* (`gh_repo_direct`) |
| 🧩 局部模块 | **[codeaashu/Rescript](https://github.com/codeaashu/Rescript)** | ★11 · TypeScript · MIT · 2026-08 | `lib/fillers.ts`, `lib/edits.ts` | 独立封装 lib/fillers.ts 口癖识别与 lib/edits.ts 非破坏性剪切表算法，零后端纯 WASM 架构 — *来源：11 星纯浏览器端应用，藏在长尾分片 2* (`gh_repo_direct`) |
| 🧩 局部模块 | **[ourarash/VidCleanser](https://github.com/ourarash/VidCleanser)** | ★0 · Python · NoLicense · 2025-05 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | — | 将静音（silence_remover）、口癖（filler_remover）与咳嗽杂音（cough_remover）解耦为三套独立处理器 — *来源：0 星无协议冷门仓，由长尾分片 1 捞出* (`gh_repo_subtask`) |
| 🔄 跨界同构 | **[modelscope/FunClip](https://github.com/modelscope/FunClip)** | ★6650 · Python · MIT · 2026-11 | `funclip/` | 中文语音识别与大模型语义选段剪辑的工业级开源范例，可借鉴其中文时间戳与说话人分段逻辑 — *来源：偏中文 FunASR + 说话人剪辑，通过代码指纹与 awesome 双通道捕获* (`awesome_list, gh_code_fingerprint`) |
| 🧱 现成积木 | **[nyrahealth/CrisperWhisper](https://github.com/nyrahealth/CrisperWhisper)** | ★1507 · Python · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | `alignment.py`, `confidence.py` | 【王牌发现】专为逐字原样转写（完整保留 'um'/'uh' 口癖、结巴停顿与气口）和毫秒级词对齐优化的 Whisper 变体 — *来源：学术论文/模型名 CrisperWhisper，常规视频剪辑词搜不到，靠 HuggingFace Papers 通道捕获！* (`hf_papers`) |
| 🧱 现成积木 | **[bbc/react-transcript-editor](https://github.com/bbc/react-transcript-editor)** | ★624 · JavaScript · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | 专业级音视频词级转录稿编辑与时间轴联动 React UI 组件，适合构建可视化定剪界面 — *来源：BBC 开源媒体组件，通过 npm 注册表反向寻仓捕获* (`pkg_npm`) |

### 子任务 `st3`：词级时间轴精准对齐（Word-level Forced Alignment）
> 实现毫秒级逐词时间戳对齐，解决 Whisper 原始句级时间戳漂移问题

| 角色 | 仓库 | 状态 / 排雷标 | 重点路径 / 本地检出 | 具体参考价值 & 捕获来源 |
| :--- | :--- | :--- | :--- | :--- |
| 🧩 局部模块 | **[remotion-dev/skills](https://github.com/remotion-dev/skills)** | ★8329 · TypeScript · NoLicense · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | `skills/remotion-captions/` | 官方整理的 remotion-captions 词级分页、高亮动效与 Whisper 同步工程规范 — *来源：藏在官方 skills 集合仓子目录里的词级字幕最佳实践，由长尾分片 4 挖出* (`awesome_list`) |
| 🧩 局部模块 | **[MahmoudAshraf97/whisper-diarization](https://github.com/MahmoudAshraf97/whisper-diarization)** | ★5676 · Jupyter Notebook · BSD-2-Clause · 2026-08 | — | 组合 Demucs 人声分离 + faster-whisper + ctc-forced-aligner 词级对齐 + NeMo 说话人分离与标点恢复的硬核替代方案 — *来源：5.6k 星，仅在二跳由 m-bain 作者立项调研期 Star 回溯捕获！* (`snowball_author_stars`) |
| 🧩 局部模块 | **[absadiki/subsai](https://github.com/absadiki/subsai)** | ★1683 · Python · GPL-3.0 · 2026-04 · [⚖️GPL-3.0强传染协议] | — | 将 Whisper 家族、Silero VAD、ffsubsync 与 pysubs2 串成完整插件化字幕流水线的工程范例 — *来源：由 pysubs2+whisper 与 faster-whisper+silero-vad 双代码指纹共振捕获* (`awesome_list, gh_code_fingerprint`) |
| 🧩 局部模块 | **[KalebJS/whispermlx](https://github.com/KalebJS/whispermlx)** | ★79 · Python · BSD-2-Clause · 2026-11 | — | Apple Silicon MLX 加速版 WhisperX，完整保留词级强制对齐与测试集（tests/test_alignment.py） — *来源：79 星社区进化版 Fork，由 whisperX 活跃 Fork 滚雪球捕获* (`snowball_active_fork`) |
| 🧩 局部模块 | **[codeaashu/Rescript](https://github.com/codeaashu/Rescript)** | ★11 · TypeScript · MIT · 2026-08 | `lib/fillers.ts`, `lib/edits.ts` | 独立封装 lib/fillers.ts 口癖识别与 lib/edits.ts 非破坏性剪切表算法，零后端纯 WASM 架构 — *来源：11 星纯浏览器端应用，藏在长尾分片 2* (`gh_repo_direct`) |
| 🧩 局部模块 | **[leogaudin/opencaptions](https://github.com/leogaudin/opencaptions)** | ★10 · TypeScript · AGPL-3.0 · 2026-11 · [⚖️AGPL-3.0强传染协议] | — | Faster-Whisper + Rust 渲染后端的自托管逐词动画字幕系统，含交互式纠错时间轴 — *来源：10 星新项目，通过社区 search_web 命中* (`host_search_web`) |
| 🧩 局部模块 | **[hali0515/VoxWeave](https://github.com/hali0515/VoxWeave)** | ★3 · Python · MIT · 2026-11 | — | 人声分离 + Silero VAD 跳过背景音乐/歌曲防 Whisper 幻觉 + 强制对齐，适合含 BGM 的播客/视频 — *来源：3 星动漫字幕垂类项目，由长尾分片 1 捞出* (`gh_repo_subtask`) |
| 🧩 局部模块 | **[beshkenadze/alignment-benchmark](https://github.com/beshkenadze/alignment-benchmark)** | ★1 · Python · NoLicense · 2026-03 · [⚠️无开源协议·仅限借鉴思路] | — | 横向对比 ctc_aligner / faster-whisper / MFA / parakeet_tdt 等 9 种词级对齐方案精度与延迟，选型神器 — *来源：1 星无协议评测仓，藏在长尾分片 1 被子智能体救回* (`gh_repo_subtask`) |
| 🧩 局部模块 | **[bluesfalls/subtitle-alignment-workflow](https://github.com/bluesfalls/subtitle-alignment-workflow)** | ★0 · Python · MIT · 2026-08 · [🌱0星冷门] [🔇极简/无README·靠源码体检] | `scripts/align_forced.py`, `scripts/apply_anchors.py` · [本地已检出](file:///C:/Users/zzg/.gemini/antigravity/brain/3ee51773-3195-42c3-ae5b-33fa948e21fe/scratch/live_demo/repos/bluesfalls__subtitle-alignment-workflow) | 针对长剧集/播客 SRT 的锚点生成、强制对齐与对齐失败挽救（rescue）工作流脚本 — *来源：0 星且 0 字节 README，靠源码目录树体检保住* (`gh_repo_subtask`) |
| 🔄 跨界同构 | **[SubtitleEdit/subtitleedit](https://github.com/SubtitleEdit/subtitleedit)** | ★15157 · C# · MIT · 2026-11 | — | 沉淀十余年的波形对齐、ASS 卡拉 OK 样式引擎、智能换行断句启发式规则宝库 — *来源：C# 桌面老牌字幕神器，常被 Python/TS AI 检索遗漏，由长尾分片 4 捞回* (`awesome_list, snowball_author_stars`) |
| 🔄 跨界同构 | **[smacke/ffsubsync](https://github.com/smacke/ffsubsync)** | ★7971 · Python · MIT · 2026-07 | — | VAD + FFT 互相关算法将字幕精确对齐到人声波形，适合粗剪后二次校对字幕漂移 — *来源：定位为字幕漂移校正工具，由长尾分片 4 跨界召回* (`awesome_list`) |
| 🔄 跨界同构 | **[modelscope/FunClip](https://github.com/modelscope/FunClip)** | ★6650 · Python · MIT · 2026-11 | `funclip/` | 中文语音识别与大模型语义选段剪辑的工业级开源范例，可借鉴其中文时间戳与说话人分段逻辑 — *来源：偏中文 FunASR + 说话人剪辑，通过代码指纹与 awesome 双通道捕获* (`awesome_list, gh_code_fingerprint`) |
| 🔄 跨界同构 | **[thuhcsi/NeuFA](https://github.com/thuhcsi/NeuFA)** | ★78 · Python · NoLicense · 2025-01 · [⚠️无开源协议·仅限借鉴思路] | `model/neufa.py` | 双向注意力神经网络强制对齐模型，适合对中英文混合词边界精度要求极高的场景参考 — *来源：清华语音实验室学术缩写命名 NeuFA，仅通过 HuggingFace Papers 通道捕获* (`hf_papers`) |
| 🔄 跨界同构 | **[jaxgeller/yt-karaoke](https://github.com/jaxgeller/yt-karaoke)** | ★17 · Python · MIT · 2023-09 · [🕰️停更3.2年·注意依赖老化] | — | 直接将 WhisperX 词级强制对齐与自定义 ass_parser.py 结合生成逐词高亮动态卡拉 OK 字幕并烧录视频 — *来源：17 星停更 3.2 年的 YouTube 卡拉 OK 跨界老库，完全不含播客/视频剪辑词，仅靠 m-bain 作者 Star 历史挖出！* (`snowball_author_stars`) |
| 🔄 跨界同构 | **[rasinmuhammed/capshan](https://github.com/rasinmuhammed/capshan)** | ★1 · TypeScript · MIT · 2026-05 | — | 纯浏览器端（transformers.js + ffmpeg.wasm + framer-motion）实现逐词高亮动态字幕 — *来源：1 星代号命名 capshan，由长尾分片 1 捞出* (`gh_repo_subtask`) |
| 🧱 现成积木 | **[m-bain/whisperX](https://github.com/m-bain/whisperX)** | ★26193 · Python · BSD-2-Clause · 2026-11 | — | Whisper + wav2vec2 强制对齐（Forced Alignment）+ 说话人分离事实标准，根治原版时间戳漂移 — *来源：ASR 领域标杆，由社区推荐与双 awesome 列表命中* (`awesome_list, host_search_web`) |
| 🧱 现成积木 | **[FluidInference/FluidAudio](https://github.com/FluidInference/FluidAudio)** | ★3341 · Swift · Apache-2.0 · 2026-11 | — | macOS/iOS 端侧 CoreML 高速 ASR + VAD + 说话人分离底座，适合苹果生态原生桌面客户端参考 — *来源：3.3k 星 Swift/CoreML 原生音频引擎，由 trsdn/autocut README 致谢区二跳捕获* (`snowball_readme_related`) |
| 🧱 现成积木 | **[nyrahealth/CrisperWhisper](https://github.com/nyrahealth/CrisperWhisper)** | ★1507 · Python · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | `alignment.py`, `confidence.py` | 【王牌发现】专为逐字原样转写（完整保留 'um'/'uh' 口癖、结巴停顿与气口）和毫秒级词对齐优化的 Whisper 变体 — *来源：学术论文/模型名 CrisperWhisper，常规视频剪辑词搜不到，靠 HuggingFace Papers 通道捕获！* (`hf_papers`) |
| 🧱 现成积木 | **[bbc/react-transcript-editor](https://github.com/bbc/react-transcript-editor)** | ★624 · JavaScript · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | 专业级音视频词级转录稿编辑与时间轴联动 React UI 组件，适合构建可视化定剪界面 — *来源：BBC 开源媒体组件，通过 npm 注册表反向寻仓捕获* (`pkg_npm`) |
| 🧱 现成积木 | **[speech-industry/bournemouth-forced-aligner](https://github.com/speech-industry/bournemouth-forced-aligner)** | ★175 · Python · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] | `bournemouth_aligner/` | 提供 CTC/wav2vec2 音素与词级对齐及多框架对比评测脚本（evaluation/） — *来源：175 星声学/TTS 领域强制对齐器* (`gh_repo_subtask`) |
| 🧱 现成积木 | **[nyrahealth/nyra-forced-aligner](https://github.com/nyrahealth/nyra-forced-aligner)** | ★53 · Python · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | `nyra_align/` | 专为自然口语（spontaneous speech）设计的词级/音素级高速强制对齐器，直击播客即兴口语痛点 — *来源：53 星垂直对齐库，含 CrisperWhisper 对齐示例* (`gh_repo_subtask`) |

### 子任务 `st4`：动态高亮字幕烧录与合成（Animated Karaoke Captions）
> 生成短视频/播客常见的逐词高亮动态字幕（ASS/SVG/Canvas/Remotion 渲染烧录）

| 角色 | 仓库 | 状态 / 排雷标 | 重点路径 / 本地检出 | 具体参考价值 & 捕获来源 |
| :--- | :--- | :--- | :--- | :--- |
| 🧩 局部模块 | **[remotion-dev/skills](https://github.com/remotion-dev/skills)** | ★8329 · TypeScript · NoLicense · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | `skills/remotion-captions/` | 官方整理的 remotion-captions 词级分页、高亮动效与 Whisper 同步工程规范 — *来源：藏在官方 skills 集合仓子目录里的词级字幕最佳实践，由长尾分片 4 挖出* (`awesome_list`) |
| 🧩 局部模块 | **[absadiki/subsai](https://github.com/absadiki/subsai)** | ★1683 · Python · GPL-3.0 · 2026-04 · [⚖️GPL-3.0强传染协议] | — | 将 Whisper 家族、Silero VAD、ffsubsync 与 pysubs2 串成完整插件化字幕流水线的工程范例 — *来源：由 pysubs2+whisper 与 faster-whisper+silero-vad 双代码指纹共振捕获* (`awesome_list, gh_code_fingerprint`) |
| 🧩 局部模块 | **[leogaudin/opencaptions](https://github.com/leogaudin/opencaptions)** | ★10 · TypeScript · AGPL-3.0 · 2026-11 · [⚖️AGPL-3.0强传染协议] | — | Faster-Whisper + Rust 渲染后端的自托管逐词动画字幕系统，含交互式纠错时间轴 — *来源：10 星新项目，通过社区 search_web 命中* (`host_search_web`) |
| 🧩 局部模块 | **[glenwrhodes/KillerSubtitles](https://github.com/glenwrhodes/KillerSubtitles)** | ★5 · Python · MIT · 2026-07 | `killer_subtitles/compositor.py`, `killer_subtitles/ffmpeg.py` | TikTok 风格逐词高亮/卡拉 OK 描边动态字幕 Python 合成器，代码结构干净可直接借鉴 — *来源：仅 5 星新仓，命中子任务 4 检索* (`gh_repo_subtask`) |
| 🧩 局部模块 | **[diptapradipta21/zero-token-whisper-cli](https://github.com/diptapradipta21/zero-token-whisper-cli)** | ★1 · Python · MIT · 2026-11 | `subtitler.py` | 用 Faster-Whisper 直接生成带关键词高亮的 ASS 卡拉 OK 字幕并调用 FFmpeg 离线烧录 — *来源：1 星单文件小工具，专注零云端 ASS 卡拉 OK 字幕* (`gh_repo_subtask`) |
| 🧩 局部模块 | **[ybaler/capkit-lite](https://github.com/ybaler/capkit-lite)** | ★0 · Python · MIT · 2026-07 · [🌱0星冷门] | `capkit_lite.py` | 零额外依赖的单文件 Python 逐词高亮动态字幕渲染实现，极易阅读和魔改 — *来源：0 星极简单文件仓库，常规搜索完全不可见* (`gh_repo_subtask`) |
| 🔄 跨界同构 | **[SubtitleEdit/subtitleedit](https://github.com/SubtitleEdit/subtitleedit)** | ★15157 · C# · MIT · 2026-11 | — | 沉淀十余年的波形对齐、ASS 卡拉 OK 样式引擎、智能换行断句启发式规则宝库 — *来源：C# 桌面老牌字幕神器，常被 Python/TS AI 检索遗漏，由长尾分片 4 捞回* (`awesome_list, snowball_author_stars`) |
| 🔄 跨界同构 | **[jaxgeller/yt-karaoke](https://github.com/jaxgeller/yt-karaoke)** | ★17 · Python · MIT · 2023-09 · [🕰️停更3.2年·注意依赖老化] | — | 直接将 WhisperX 词级强制对齐与自定义 ass_parser.py 结合生成逐词高亮动态卡拉 OK 字幕并烧录视频 — *来源：17 星停更 3.2 年的 YouTube 卡拉 OK 跨界老库，完全不含播客/视频剪辑词，仅靠 m-bain 作者 Star 历史挖出！* (`snowball_author_stars`) |
| 🔄 跨界同构 | **[rasinmuhammed/capshan](https://github.com/rasinmuhammed/capshan)** | ★1 · TypeScript · MIT · 2026-05 | — | 纯浏览器端（transformers.js + ffmpeg.wasm + framer-motion）实现逐词高亮动态字幕 — *来源：1 星代号命名 capshan，由长尾分片 1 捞出* (`gh_repo_subtask`) |
| 🧱 现成积木 | **[remotion-dev/remotion](https://github.com/remotion-dev/remotion)** | ★76467 · TypeScript · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | 若追求超越 ASS 滤镜的 Web 级高级动效逐词字幕（配合 remotion-dev/skills 里的 remotion-captions），此为最强底座 — *来源：React 可编程视频框架，靠 npm 字幕包关联与 awesome 列表高共振排第一* (`awesome_list, pkg_npm, snowball_author_stars`) |
| 🧱 现成积木 | **[tkarabela/pysubs2](https://github.com/tkarabela/pysubs2)** | ★455 · Python · MIT · 2026-11 | — | Python 生成/编辑 ASS 卡拉 OK 标签（\k/\kf）与特效样式的必备轻量底座库 — *来源：底层字幕格式库，描述中不含 AI/短视频词，通过代码指纹与分片 2 召回* (`gh_code_fingerprint`) |

## 三、 📊 召回通道贡献与增量深挖审计

| 召回通道 | 捕获独立仓库数 | 最终入选高价值参考数 |
| :--- | :---: | :---: |
| `snowball_author_stars` | 416 | 5 |
| `awesome_list` | 151 | 10 |
| `gh_repo_subtask` | 71 | 18 |
| `pkg_npm` | 52 | 2 |
| `gh_code_fingerprint` | 50 | 4 |
| `gh_repo_direct` | 33 | 6 |
| `pkg_crates` | 23 | 2 |
| `snowball_active_fork` | 23 | 2 |
| `gh_issues` | 21 | 0 |
| `gh_issues_mention` | 16 | 0 |
| `host_search_web` | 12 | 6 |
| `snowball_readme_link` | 10 | 2 |
| `hf_papers` | 7 | 2 |
| `hn_story` | 5 | 1 |
| `pkg_go` | 3 | 0 |
| `pkg_pypi` | 3 | 0 |
| `snowball_readme_related` | 3 | 1 |
| `arxiv_paper` | 2 | 0 |
| `gh_repo_cross` | 1 | 1 |

- **硬红线剔除明细**：`unavailable`: 8, `empty_shell`: 13
- **增量定向追击指令**：如需排除已审阅仓库、以特定种子继续深挖某一子任务，可运行：
  ```bash
  gh-ref pursue --session demo_vid --subtask st1 --seeds owner/repo
  ```
