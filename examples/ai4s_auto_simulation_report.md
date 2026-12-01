# 🗺️ 开源参考全景作战地图：寻找可用于参考和借鉴的「AI4Science 自动化仿真」GitHub 开源项目：覆盖 CFD/FEM/PDE 物理场仿真 Agent（OpenFOAM/FEniCS/ANSYS/COMSOL/SU2）、分子动力学与量子化学/材料计算 Agent（LAMMPS/VASP/GROMACS/ASE/DFT）、通用自动建模-求解-报错自修-后处理科研计算 Agent 以及仿真求解器 MCP/Skill 封装

> **会话 ID**：`ai4s-auto-sim-v1` · **探索轮次**：3 轮 · **收敛状态**：Round 3 marginal gain 1.0% < 5% threshold
> **完整性审计**：共触达 **646** 个独立仓库，硬红线剔除空壳/模板/投毒 **7** 个，主从大模型 100% 审阅 **639** 个，保留全部合格参考 **299** 个（核心精选 **257** 个 + 长尾合格备查 **42** 个）。

## 一、 🎯 全貌直接对标池（Direct Peers）

| 仓库 | 状态 / 协议 / 排雷标 | 捕获通道 & 防漏来源 | 核心参考价值 | 本地检出 |
| :--- | :--- | :--- | :--- | :--- |
| **[neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp)** | ★3538 · Python · MIT · 2026-11 | 通道 `snowball_author_stars` | FreeCAD MCP服务 | — |
| **[wzyn20051216/solidworks-automation-skill](https://github.com/wzyn20051216/solidworks-automation-skill)** | ★2847 · Python · MIT · 2026-11 | 通道 `snowball_author_stars` | SW自动化Skill/MCP | — |
| **[matlab/simulink-agentic-toolkit](https://github.com/matlab/simulink-agentic-toolkit)** | ★1406 · HTML · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | 通道 `snowball_author_stars` | Simulink智能体套件 | — |
| **[eyfel/mcp-server-solidworks](https://github.com/eyfel/mcp-server-solidworks)** | ★541 · Python · AGPL-3.0 · 2026-10 · [⚖️AGPL-3.0强传染协议] | 通道 `snowball_author_stars` | SolidWorks MCP | — |
| **[csml-rpi/Foam-Agent](https://github.com/csml-rpi/Foam-Agent)** | ★377 · Python · MIT · 2026-11 | 通道 `arxiv_paper, gh_code_fingerprint, hf_papers, host_search_web, snowball_author_stars, snowball_readme_link` | OpenFOAM多智能体全流程 | — |
| **[microsoft/discovery](https://github.com/microsoft/discovery)** | ★294 · Python · MIT · 2026-11 | 通道 `gh_code_fingerprint` | 微软科学发现多智能体平台 | — |
| **[ai4s-research/ai4s-skills](https://github.com/ai4s-research/ai4s-skills)** | ★277 · Python · MIT · 2026-07 | 通道 `host_search_web` | AI4S科研实验技能集 | — |
| **[ChatMol/gromacs_copilot](https://github.com/ChatMol/gromacs_copilot)** | ★265 · Python · NOASSERTION · 2025-09 · [⚠️无开源协议·仅限借鉴思路] | 通道 `host_search_web` | GROMACS仿真LLM助手 | — |
| **[ur-whitelab/MDCrow](https://github.com/ur-whitelab/MDCrow)** | ★250 · Jupyter Notebook · MIT · 2026-01 | 通道 `gh_repo_direct, host_search_web` | LLM驱动分子动力学仿真 | — |
| **[Terry-cyx/MetaOpenFOAM](https://github.com/Terry-cyx/MetaOpenFOAM)** | ★211 · Jupyter Notebook · GPL-3.0 · 2026-04 · [⚖️GPL-3.0强传染协议] | 通道 `gh_repo_direct` | OpenFOAM多智能体名作 | — |
| **[argonne-lcf/ChemGraph](https://github.com/argonne-lcf/ChemGraph)** | ★175 · Python · Apache-2.0 · 2026-11 | 通道 `gh_code_fingerprint` | 阿贡实验室计算化学工作流体 | — |
| **[jinzhezenggroup/computational-chemistry-agent-skills](https://github.com/jinzhezenggroup/computational-chemistry-agent-skills)** | ★166 · Python · LGPL-3.0 · 2026-11 | 通道 `snowball_author_stars` | 计算化学Agent技能库 | — |
| **[webworn/openfoam-mcp-server](https://github.com/webworn/openfoam-mcp-server)** | ★131 · C++ · NOASSERTION · 2026-01 · [⚠️无开源协议·仅限借鉴思路] | 通道 `snowball_author_stars` | OpenFOAM排错MCP | — |
| **[InviscidAI/OpenReynolds](https://github.com/InviscidAI/OpenReynolds)** | ★127 · Python · MIT · 2026-11 | 通道 `gh_code_fingerprint` | OpenFOAM智能体CFD | — |
| **[SciMate-AI/HPC-Skills](https://github.com/SciMate-AI/HPC-Skills)** | ★109 · Python · MIT · 2026-04 | 通道 `host_search_web` | HPC多求解器Agent技能 | — |
| **[ConMoo/ChatCFD](https://github.com/tianhanz/ChatCFD)** | ★75 · Python · NOASSERTION · 2026-04 · [⚠️无开源协议·仅限借鉴思路] [🔇极简/无README·靠源码体检] | 通道 `arxiv_paper` | ChatCFD自动CFD仿真 | — |
| **[csml-rpi/AI-CFD-Scientist](https://github.com/csml-rpi/AI-CFD-Scientist)** | ★65 · Python · NoLicense · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | 通道 `hf_papers, host_search_web` | CFD科研闭环多智能体 | — |
| **[csml-rpi/cfd-scientist](https://github.com/csml-rpi/AI-CFD-Scientist)** | ★65 · Python · NoLicense · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | 通道 `hf_papers` | CFD自动仿真Agent | — |
| **[lamm-mit/MechAgents](https://github.com/lamm-mit/MechAgents)** | ★58 · Jupyter Notebook · Apache-2.0 · 2024-02 · [🕰️停更2.8年·注意依赖老化] | 通道 `hf_papers` | MIT多Agent力学有限元 | — |
| **[YYgroup/AutoCFD](https://github.com/YYgroup/AutoCFD)** | ★57 · C++ · GPL-3.0 · 2026-09 · [⚖️GPL-3.0强传染协议] | 通道 `hf_papers, host_search_web` | OpenFOAM自动仿真框架 | — |
| **[EarlFan/ChatCFD](https://github.com/EarlFan/ChatCFD)** | ★56 · Python · NOASSERTION · 2026-05 · [⚠️无开源协议·仅限借鉴思路] [🔇极简/无README·靠源码体检] | 通道 `host_search_web` | 端到端CFD仿真Agent | — |
| **[lamm-mit/ProtAgents](https://github.com/lamm-mit/ProtAgents)** | ★53 · Jupyter Notebook · NoLicense · 2024-06 · [⚠️无开源协议·仅限借鉴思路] | 通道 `hf_papers` | MIT蛋白MD多智能体 | — |
| **[LIRAM-LIN/AbaqusAgent](https://github.com/LIRAM-LIN/AbaqusAgent)** | ★44 · Python · MIT · 2026-06 | 通道 `hf_papers` | Abaqus有限元多智能体基准 | — |
| **[adamlaho/AMLP](https://github.com/adamlaho/AMLP)** | ★43 · Python · MIT · 2026-03 | 通道 `host_search_web` | DFT与ML势多Agent工具 | — |
| **[karthikvenkatesan-eaton/autogen_FEA](https://github.com/karthikvenkatesan-eaton/autogen_FEA)** | ★43 · Python · NoLicense · 2024-08 · [⚠️无开源协议·仅限借鉴思路] | 通道 `host_search_web` | AutoGen对话式有限元 | — |
| **[2p1c/comsol-skills](https://github.com/2p1c/comsol-skills)** | ★42 · Python · MIT · 2026-11 | 通道 `host_search_web` | COMSOL仿真技能包 | — |
| **[FredericVAN/PKU_MDAgent](https://github.com/FredericVAN/PKU_MDAgent)** | ★40 · Jupyter Notebook · GPL-3.0 · 2026-09 · [⚖️GPL-3.0强传染协议] | 通道 `gh_repo_direct` | 北大材料热力学MD智能体 | — |
| **[LZF1111/nullflux](https://github.com/LZF1111/nullflux)** | ★40 · JavaScript · Apache-2.0 · 2026-11 | 通道 `gh_repo_direct` | 多物理场CFD智能体工作台 | — |
| **[deepmodeling/build-your-agent](https://github.com/deepmodeling/build-your-agent)** | ★39 · TypeScript · MIT · 2025-07 | 通道 `snowball_author_stars` | 科研与原子计算Agent | — |
| **[sandraschi/freecad-mcp](https://github.com/sandraschi/freecad-mcp)** | ★34 · Python · MIT · 2026-11 | 通道 `gh_code_fingerprint` | FreeCAD仿真MCP封装 | — |
| **[AI4Chem/ChemistryAgent](https://github.com/AI4Chem/ChemistryAgent)** | ★30 · Python · NoLicense · 2025-06 · [⚠️无开源协议·仅限借鉴思路] | 通道 `hf_papers` | 化学材料多工具科研代理 | — |
| **[VladPyatov/CADFS](https://github.com/VladPyatov/CADFS)** | ★25 · Python · MIT · 2026-09 | 通道 `snowball_author_stars` | LLM生成CAD框架与数据 | — |
| **[S2mon123/AI_CAE_Automation](https://github.com/S2mon123/AI_CAE_Automation)** | ★23 · Python · MIT · 2026-11 | 通道 `gh_code_fingerprint` | 主流CAE软件Agent配置规范 | — |
| **[jiweiqi/sim-skills](https://github.com/jiweiqi/sim-skills)** | ★22 · ? · Apache-2.0 · 2026-05 · [📦已归档完结] | 通道 `snowball_author_stars` | 工程仿真工具Agent技能库 | — |
| **[fengxuyy/QUASAR](https://github.com/fengxuyy/QUASAR)** | ★21 · Python · MIT · 2026-11 | 通道 `gh_code_fingerprint` | 量子化学材料发现Agent | — |
| **[gchen19/AnkusDrive](https://github.com/gchen19/AnkusDrive)** | ★14 · Python · Apache-2.0 · 2026-11 | 通道 `gh_repo_direct` | FreeCAD仿真与MCP | — |
| **[woog97/cfd-agent](https://github.com/woog97/cfd-agent)** | ★14 · Python · NOASSERTION · 2025-12 · [⚠️无开源协议·仅限借鉴思路] [🔇极简/无README·靠源码体检] | 通道 `gh_repo_direct` | OpenFOAM规则库智能体 | — |
| **[AGN000/AutoFOAM](https://github.com/AGN000/AutoFOAM)** | ★13 · Python · NoLicense · 2026-07 · [⚠️无开源协议·仅限借鉴思路] | 通道 `host_search_web` | 自动OpenFOAM算例生成 | — |
| **[Chenghao-Wu/MCP_LAMMPS](https://github.com/Chenghao-Wu/MCP_LAMMPS)** | ★13 · Python · Apache-2.0 · 2025-12 · [📦已归档完结] | 通道 `host_search_web` | LAMMPS分子动力学MCP | — |
| **[shaokun-chen/Agent4Abaqus](https://github.com/shaokun-chen/Agent4Abaqus)** | ★11 · Python · MIT · 2026-03 | 通道 `gh_repo_cross` | ABAQUS有限元自动工作流 | — |
| **[deepflame-ai/flamepilot](https://github.com/deepflame-ai/flamepilot)** | ★10 · Python · NoLicense · 2026-01 · [⚠️无开源协议·仅限借鉴思路] | 通道 `snowball_author_stars` | 燃烧CFD仿真Agent | — |
| **[ostenjap/LLM-Agent-generated-Quadcopter-Prop](https://github.com/ostenjap/LLM-Agent-generated-Quadcopter-Prop)** | ★10 · Python · MIT · 2026-06 | 通道 `gh_repo_direct, hn_story` | CAD+OpenFOAM闭环 | — |
| **[jiweiqi/fluent-mcp-server](https://github.com/jiweiqi/fluent-mcp-server)** | ★9 · Python · MIT · 2025-11 · [📦已归档完结] | 通道 `snowball_author_stars` | Fluent求解器MCP服务 | — |
| **[schwallergroup/llm_adsorbate](https://github.com/schwallergroup/llm_adsorbate)** | ★9 · Python · MIT · 2026-01 | 通道 `gh_code_fingerprint` | ASE表面吸附计算代理 | — |
| **[abir0/dft-agent](https://github.com/abir0/dft-agent)** | ★8 · Python · MIT · 2025-09 | 通道 `gh_code_fingerprint` | Web版DFT计算Agent | — |
| **[Richardyangfan78/VASP_Skills](https://github.com/Richardyangfan78/VASP_Skills)** | ★8 · Python · NoLicense · 2026-02 · [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | VASP自主配置排错技能包 | — |
| **[AGN000/foam-cfd-deploy](https://github.com/AGN000/foam-cfd-deploy)** | ★6 · Python · NoLicense · 2026-04 · [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | Gmsh+CFD自动求解诊断 | — |
| **[ORNL/matsim-agents](https://github.com/ORNL/matsim-agents)** | ★6 · Python · BSD-3-Clause · 2026-11 | 通道 `gh_code_fingerprint` | ORNL材料仿真多Agent | — |
| **[BinuShefieldShifani/Batterytwin-mcp](https://github.com/BinuShefieldShifani/Batterytwin-mcp)** | ★4 · Python · MIT · 2026-07 | 通道 `gh_repo_direct` | PyBaMM电池孪生MCP | — |
| **[ruohai0925/Foam-Agent](https://github.com/ruohai0925/Foam-Agent)** | ★4 · Python · MIT · 2026-11 | 通道 `snowball_active_fork` | OpenFOAM智能体分支 | — |
| **[sirujiang/WorldSolver](https://github.com/sirujiang/WorldSolver)** | ★4 · Python · MIT · 2026-09 | 通道 `hf_papers` | 多物理场流体Agent基准 | — |
| **[Terry-cyx/newton-cli](https://github.com/Terry-cyx/newton-cli)** | ★4 · Python · MIT · 2026-04 | 通道 `snowball_author_stars` | 物理引擎Agent原生CLI | — |
| **[fzj1214/PhysicsOS](https://github.com/fzj1214/PhysicsOS)** | ★3 · Python · NoLicense · 2026-10 · [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_code_fingerprint` | 统一物理仿真Agent引擎 | — |
| **[vitorgrizzi/ChemGraph_xanes](https://github.com/vitorgrizzi/ChemGraph_xanes)** | ★3 · Python · Apache-2.0 · 2026-08 | 通道 `snowball_active_fork` | ChemGraph光谱分支 | — |
| **[jwjoo00/myOpenFoamAgent](https://github.com/jwjoo00/myOpenFoamAgent)** | ★2 · HTML · GPL-3.0 · 2026-08 · [⚖️GPL-3.0强传染协议] | 通道 `gh_repo_direct` | 自演化OpenFOAM闭环 | — |
| **[pablo-unzueta/toddgpt](https://github.com/pablo-unzueta/toddgpt)** | ★2 · Python · MIT · 2026-02 | 通道 `gh_code_fingerprint` | ASE计算化学智能体 | — |
| **[aakashoza31/physics-constrained-cfd-agent](https://github.com/aakashoza31/physics-constrained-cfd-agent)** | ★1 · Python · MIT · 2026-10 | 通道 `arxiv_paper, gh_repo_direct` | 物理约束多模态CFD验证体 | — |
| **[carlosraulps/VASP-automatization-platform](https://github.com/carlosraulps/VASP-automatization-platform)** | ★1 · Python · MIT · 2026-02 | 通道 `gh_repo_direct` | VASP高通量DFT平台 | — |
| **[CUHKSmartBuild/AutoCoSim](https://github.com/CUHKSmartBuild/AutoCoSim)** | ★1 · Python · NoLicense · 2026-07 · [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | BES-CFD联合仿真智能体 | — |
| **[dlam12138/DFT-Workbench](https://github.com/dlam12138/DFT-Workbench)** | ★1 · Python · AGPL-3.0 · 2026-11 · [⚖️AGPL-3.0强传染协议] | 通道 `gh_repo_direct` | VASP+MCP材料工作台 | — |
| **[elsieyang0204/LLM_hybridmaterialAgent](https://github.com/elsieyang0204/LLM_hybridmaterialAgent)** | ★1 · Python · NoLicense · 2026-04 · [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_code_fingerprint` | 混合材料设计多Agent | — |
| **[FredericVAN/PKU_MDAgent2](https://github.com/FredericVAN/PKU_MDAgent2)** | ★1 · HTML · Apache-2.0 · 2026-09 | 通道 `hf_papers, host_search_web` | LAMMPS推理与MD智能体 | — |
| **[g42alaxy/QuMOF](https://github.com/g42alaxy/QuMOF)** | ★1 · Python · CC0-1.0 · 2026-10 | 通道 `gh_code_fingerprint` | 自然语言MOF量子计算 | — |
| **[Hariharan79/research-agent](https://github.com/Hariharan79/research-agent)** | ★1 · TypeScript · MIT · 2026-08 | 通道 `gh_repo_direct` | VASP收敛排障持久化代理 | — |
| **[huxinyu190/vasp-calculation-assistant](https://github.com/huxinyu190/vasp-calculation-assistant)** | ★1 · Python · MIT · 2026-11 | 通道 `gh_repo_direct` | VASP全流程Agent技能 | — |
| **[InkedWings/chemgraph_polaris_local](https://github.com/InkedWings/chemgraph_polaris_local)** | ★1 · Python · NoLicense · 2026-05 · [⚠️无开源协议·仅限借鉴思路] [🔇极简/无README·靠源码体检] | 通道 `gh_code_fingerprint` | LangGraph计算化学仿真 | — |
| **[kalagotla/agentic-openfoam-fsu](https://github.com/kalagotla/agentic-openfoam-fsu)** | ★1 · Python · MIT · 2026-10 | 通道 `gh_code_fingerprint` | OpenFOAM代理与MCP | — |
| **[KarimmYasser/NU-research-intern](https://github.com/KarimmYasser/NU-research-intern)** | ★1 · Python · NoLicense · 2026-08 · [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | 本地LLM生成CFD算例 | — |
| **[linj1302/AI4S-M](https://github.com/linj1302/AI4S-M)** | ★1 · Python · NoLicense · 2026-07 · [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | VASP/LAMMPS智能体 | — |
| **[MatAgentHub/crystalk](https://github.com/MatAgentHub/crystalk)** | ★1 · Python · MIT · 2025-09 | 通道 `gh_code_fingerprint` | 自然语言晶体结构编辑 | — |
| **[shiswang/matcalc-agent](https://github.com/shiswang/matcalc-agent)** | ★1 · Python · MIT · 2026-11 | 通道 `gh_repo_direct` | VASP/ASE材料MCP | — |
| **[tinySage/wingloop_llm](https://github.com/tinySage/wingloop_llm)** | ★1 · Python · NoLicense · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | 审计型CFD自修优化闭环 | — |
| **[Zyzhan417/FoamMate](https://github.com/Zyzhan417/FoamMate)** | ★1 · Python · MIT · 2026-11 | 通道 `gh_repo_direct` | OpenFOAM确定性门控基准 | — |
| **[2227926638/Auto-computation-catalysis-research-Agent](https://github.com/2227926638/Auto-computation-catalysis-research-Agent)** | ★0 · Python · NoLicense · 2026-06 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_code_fingerprint` | 催化计算科研Agent框架 | — |
| **[aaroshdahal/agentic_fracture](https://github.com/aaroshdahal/agentic_fracture)** | ★0 · Python · MIT · 2026-04 · [🌱0星冷门] | 通道 `gh_repo_direct` | 多Agent驱动FEniCS | — |
| **[ac12644/langevin](https://github.com/ac12644/langevin)** | ★0 · Python · MIT · 2026-11 · [🌱0星冷门] | 通道 `gh_repo_direct` | OpenMM MD自校验代理 | — |
| **[AdvancedPhotonSource/APEXA-APS-Beamline-Assistant](https://github.com/AdvancedPhotonSource/APEXA-APS-Beamline-Assistant)** | ★0 · Python · NOASSERTION · 2026-11 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_code_fingerprint` | 光束线GSAS-II智能体 | — |
| **[AhmedMohamed-93/cfd-simulation-copilot](https://github.com/AhmedMohamed-93/cfd-simulation-copilot)** | ★0 · Python · NoLicense · 2026-08 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | RAG+物理校验CFD助手 | — |
| **[Albert9930/cfd-llm-agent](https://github.com/Albert9930/cfd-llm-agent)** | ★0 · C++ · NoLicense · 2026-11 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | 翼型CFD仿真LLM代理 | — |
| **[alecyiu/wingstudio](https://github.com/alecyiu/wingstudio)** | ★0 · Python · MIT · 2026-11 · [🌱0星冷门] | 通道 `gh_repo_direct` | 翼型OpenFOAM仿真代理 | — |
| **[Beichen-Dai/persistent-research-agent](https://github.com/Beichen-Dai/persistent-research-agent)** | ★0 · Python · MIT · 2026-10 · [🌱0星冷门] | 通道 `gh_repo_direct` | 低成本LAMMPS端到端研究体 | — |
| **[brtboi/chem_llm](https://github.com/brtboi/chem_llm)** | ★0 · Python · MIT · 2026-11 · [🌱0星冷门] | 通道 `gh_code_fingerprint` | 材料计算化学智能体 | — |
| **[c6ai/MetaOpenFOAM](https://github.com/c6ai/MetaOpenFOAM)** | ★0 · Jupyter Notebook · GPL-3.0 · 2026-05 · [🌱0星冷门] [⚖️GPL-3.0强传染协议] | 通道 `snowball_active_fork` | MetaOpenFOAM分支 | — |
| **[cla5hr/focus-llm-agent](https://github.com/cla5hr/focus-llm-agent)** | ★0 · Python · NoLicense · 2026-07 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | 自然语言生成CFD算例 | — |
| **[conkats/cfd-ai-agent-optimizer](https://github.com/conkats/cfd-ai-agent-optimizer)** | ★0 · Python · GPL-3.0 · 2026-05 · [🌱0星冷门] [⚖️GPL-3.0强传染协议] | 通道 `gh_repo_direct` | AI团队CFD形状优化 | — |
| **[delip/chemgraph](https://github.com/delip/chemgraph)** | ★0 · Jupyter Notebook · Apache-2.0 · 2025-08 · [🌱0星冷门] | 通道 `gh_code_fingerprint` | ASE多智能体计算化学 | — |
| **[DreamLufei/2d-mobility](https://github.com/DreamLufei/2d-mobility)** | ★0 · Python · MIT · 2026-11 · [🌱0星冷门] | 通道 `gh_code_fingerprint` | 二维材料迁移率智能体 | — |
| **[EzardShih/OpenNavier](https://github.com/EzardShih/OpenNavier)** | ★0 · Python · NoLicense · 2026-05 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_code_fingerprint` | CFD+CAD+网格MCP栈 | — |
| **[jiafanlearner/vasp-band-agent](https://github.com/jiafanlearner/vasp-band-agent)** | ★0 · Python · NoLicense · 2026-11 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | VASP能带收敛Agent | — |
| **[JohnFengg/SIMCore](https://github.com/JohnFengg/SIMCore)** | ★0 · Python · MIT · 2026-09 · [🌱0星冷门] | 通道 `gh_repo_direct` | VASP DFT确定性管线 | — |
| **[Kirti052004/EcoLoop-Physical-Al](https://github.com/Kirti052004/EcoLoop-Physical-Al)** | ★0 · Python · NoLicense · 2026-07 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | 建筑能耗MCP仿真Agent | — |
| **[liuyuquan2002/MDagent](https://github.com/liuyuquan2002/MDagent)** | ★0 · Python · MIT · 2026-07 · [🌱0星冷门] | 通道 `gh_repo_direct` | 多引擎MD/DFT自动平台 | — |
| **[liyu230405/dftforge](https://github.com/liyu230405/dftforge)** | ★0 · Python · NoLicense · 2026-11 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | 多引擎确定性DFT智能体 | — |
| **[mkrajew/cfd-agent](https://github.com/mkrajew/cfd-agent)** | ★0 · Python · MIT · 2026-11 · [🌱0星冷门] | 通道 `gh_repo_direct` | 自然语言OpenFOAM代理 | — |
| **[ottonic/simulation-mcp-server](https://github.com/ottonic/simulation-mcp-server)** | ★0 · TypeScript · MIT · 2026-10 · [🌱0星冷门] | 通道 `pkg_npm` | Gmsh+Elmer仿真MCP | — |
| **[PranaySaiVanam/cfd-agent](https://github.com/PranaySaiVanam/cfd-agent)** | ★0 · Python · NoLicense · 2026-10 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | OpenFOAM自动求解审计 | — |
| **[RunningStone/PhySimAgent](https://github.com/RunningStone/PhySimAgent)** | ★0 · Python · NoLicense · 2026-09 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | 多物理场仿真闭环Agent | — |
| **[sadmanshababkabir/Moleculer-dynamics-replication-agent](https://github.com/sadmanshababkabir/Moleculer-dynamics-replication-agent)** | ★0 · Python · MIT · 2026-08 · [🌱0星冷门] | 通道 `gh_repo_direct` | PDF复现LAMMPS仿真 | — |
| **[seunghanJung/amr-remeshing-agent-demo](https://github.com/seunghanJung/amr-remeshing-agent-demo)** | ★0 · HTML · NoLicense · 2026-11 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | LLM驱动SU2自适应网格 | — |
| **[snehalnair/disorder-screening-agent](https://github.com/snehalnair/disorder-screening-agent)** | ★0 · Python · NoLicense · 2026-05 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_code_fingerprint` | 无序掺杂材料筛选Agent | — |
| **[tianhanz/ChatCFD-cc](https://github.com/tianhanz/ChatCFD-cc)** | ★0 · Python · NOASSERTION · 2026-03 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] [🔇极简/无README·靠源码体检] | 通道 `gh_repo_direct` | ChatCFD开源自动化分支 | — |
| **[xieyp-nihao/chem-agent](https://github.com/xieyp-nihao/chem-agent)** | ★0 · Python · NoLicense · 2026-11 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | 论文提取转VASP输入代理 | — |
| **[zenor-ode/cfd-agent](https://github.com/zenor-ode/cfd-agent)** | ★0 · Python · NoLicense · 2026-07 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | 通道 `gh_repo_direct` | 物理判据驱动CFD自修体 | — |

## 二、 🧩 按目标子任务拆解的参考矩阵

### 子任务 `S1`：CFD / FEM / PDE 物理场自动仿真 Agent（OpenFOAM / FEniCS / SU2 / ANSYS / COMSOL）
> 自然语言驱动网格划分、边界条件配置、求解器脚本生成、发散/报错自修复与流场/力学后处理的端到端仿真 Agent

| 角色 | 仓库 | 状态 / 排雷标 | 重点路径 / 本地检出 | 具体参考价值 & 捕获来源 |
| :--- | :--- | :--- | :--- | :--- |
| 🧩 局部模块 | **[svd-ai-lab/sim-cli](https://github.com/svd-ai-lab/sim-cli)** | ★257 · Python · Apache-2.0 · 2026-11 | — | CAE/CFD文件解析CLI (`snowball_author_stars, snowball_readme_link`) |
| 🧩 局部模块 | **[llnl/paraview_mcp](https://github.com/llnl/paraview_mcp)** | ★74 · Python · BSD-3-Clause · 2026-04 | — | ParaView视觉后处理MCP (`gh_repo_cross`) |
| 🧩 局部模块 | **[HenningScheufler/pybFoam](https://github.com/HenningScheufler/pybFoam)** | ★56 · C++ · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] | — | OpenFOAM的Py绑定 (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[NLR-Theseus/cfdllmbench](https://github.com/NLR-Theseus/cfdllmbench)** | ★49 · Python · BSD-3-Clause · 2026-10 | — | CFD/FOAM智能体评测集 (`snowball_author_stars`) |
| 🧩 局部模块 | **[NREL-Theseus/cfdllmbench](https://github.com/NLR-Theseus/cfdllmbench)** | ★49 · Python · BSD-3-Clause · 2026-10 | — | NREL CFD评测基准 (`hf_papers, snowball_readme_related`) |
| 🧩 局部模块 | **[kahilah/ct2foam](https://github.com/kahilah/ct2foam)** | ★36 · Python · NOASSERTION · 2026-09 · [⚠️无开源协议·仅限借鉴思路] | — | Cantera转FOAM工具 (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[FoamScience/foam-language-server](https://github.com/FoamScience/foam-language-server)** | ★33 · TypeScript · NoLicense · 2026-10 · [⚠️无开源协议·仅限借鉴思路] | — | OpenFOAM语法校验LSP (`pkg_npm`) |
| 🧩 局部模块 | **[FoamScience/OpenFOAM-Multi-Objective-Optimization](https://github.com/FoamScience/OpenFOAM-Multi-Objective-Optimization)** | ★26 · Python · NoLicense · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | OpenFOAM多目标优化 (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[iydon/of.yaml](https://github.com/iydon/of.yaml)** | ★17 · Python · GPL-3.0 · 2023-08 · [🕰️停更3.2年·注意依赖老化] [⚖️GPL-3.0强传染协议] | — | YAML配置OpenFOAM (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[google/feabench](https://github.com/google/feabench)** | ★14 · Python · Apache-2.0 · 2025-05 · [📦已归档完结] | — | Google有限元推理基准 (`hf_papers`) |
| 🧩 局部模块 | **[gerlero/styro](https://github.com/gerlero/styro)** | ★13 · Python · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] | — | OpenFOAM包管理器 (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[FOSSEE/CFD-Case-Study-Simulations](https://github.com/FOSSEE/CFD-Case-Study-Simulations)** | ★9 · ? · NoLicense · 2021-04 · [🕰️停更5.6年·注意依赖老化] [⚠️无开源协议·仅限借鉴思路] [🔇极简/无README·靠源码体检] | — | OpenFOAM算例语料库 (`snowball_author_stars`) |
| 🧩 局部模块 | **[svd-ai-lab/cae-bench](https://github.com/svd-ai-lab/cae-bench)** | ★7 · Python · Apache-2.0 · 2026-10 | — | 真实CAE软件Agent基准 (`snowball_author_stars`) |
| 🧩 局部模块 | **[OSEL-DAM/SimEval](https://github.com/OSEL-DAM/SimEval)** | ★6 · HTML · CC0-1.0 · 2026-10 | — | PDE仿真可信度验证集 (`awesome_list`) |
| 🧩 局部模块 | **[wuyueteng/TurboAgent-prompts](https://github.com/wuyueteng/TurboAgent-prompts)** | ★2 · ? · MIT · 2026-03 | — | 叶轮CFD/FEA提示词 (`gh_repo_direct`) |
| 🧩 局部模块 | **[DimensionLab/frontier-connectors](https://github.com/DimensionLab/frontier-connectors)** | ★0 · Python · Apache-2.0 · 2026-10 · [🌱0星冷门] | — | CFD求解器数据连接器 (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[ignaciofuertecarrasco/turboai-agent](https://github.com/ignaciofuertecarrasco/turboai-agent)** | ★0 · Python · MIT · 2026-11 · [🌱0星冷门] | — | CFD与传热MCP服务端 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[1ove9/antenna-forge](https://github.com/1ove9/antenna-forge)** | ★1039 · Python · MIT · 2026-06 | — | 电磁FDTD求解器逆向闭环 (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[qiskit-community/qiskit-metal](https://github.com/qiskit-community/qiskit-metal)** | ★438 · Python · Apache-2.0 · 2026-11 | — | 量子芯片设计与FEM栈 (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[AI4Science-WestlakeU/diffphycon](https://github.com/AI4Science-WestlakeU/diffphycon)** | ★52 · Jupyter Notebook · MIT · 2025-11 | — | 扩散模型物理仿真控制 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[EUCLID-code/EUCLID-hyperelasticity](https://github.com/EUCLID-code/EUCLID-hyperelasticity)** | ★32 · HTML · GPL-3.0 · 2025-02 · [⚖️GPL-3.0强传染协议] | — | FEM超弹性本构方程发现 (`awesome_list`) |
| 🔄 跨界同构 | **[SmartFlow-AI4CFD/SmartFlow](https://github.com/SmartFlow-AI4CFD/SmartFlow)** | ★28 · Python · GPL-3.0 · 2025-08 · [⚖️GPL-3.0强传染协议] | — | 求解器无关CFD强化学习耦合 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[PgUpDn/urban-cooling-agent](https://github.com/PgUpDn/urban-cooling-agent)** | ★5 · Python · NoLicense · 2026-04 · [⚠️无开源协议·仅限借鉴思路] | — | 城市微气候CFD智能体 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[adubusi/AI_Family](https://github.com/adubusi/AI_Family)** | ★1 · Python · MIT · 2026-05 | — | 建筑物理仿真多智能体 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[ThomasSchmiegelt/ema-motor-analysis](https://github.com/ThomasSchmiegelt/ema-motor-analysis)** | ★1 · Python · NOASSERTION · 2026-10 · [⚠️无开源协议·仅限借鉴思路] | — | 电机多物理场CAE编排流 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[zhaoliuxin926-ux/tpms-explorer](https://github.com/zhaoliuxin926-ux/tpms-explorer)** | ★1 · TypeScript · MIT · 2026-11 | — | 晶格逆向设计CAE工作台 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[abdul-basit-ai/Pyspice-Openfoam-agent](https://github.com/abdul-basit-ai/Pyspice-Openfoam-agent)** | ★0 · Python · MIT · 2026-10 · [🌱0星冷门] | — | SPICE与CFD协同优化 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[aimtyaem/matlab-simscape-transient-ai-classifier](https://github.com/aimtyaem/matlab-simscape-transient-ai-classifier)** | ★0 · MATLAB · NoLicense · 2026-07 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | — | Simscape流体仿真流 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[JunhongZhuDev/sci-agent](https://github.com/JunhongZhuDev/sci-agent)** | ★0 · Python · MIT · 2026-10 · [🌱0星冷门] | — | CFD/FEM文献Agent (`gh_repo_direct`) |
| 🧱 现成积木 | **[NVIDIA/physicsnemo](https://github.com/NVIDIA/physicsnemo)** | ★3488 · Python · Apache-2.0 · 2026-11 | — | NVIDIA物理ML仿真基座 (`snowball_author_stars`) |
| 🧱 现成积木 | **[tum-pbs/PhiFlow](https://github.com/tum-pbs/PhiFlow)** | ★1960 · Python · MIT · 2026-07 | — | 可微PDE物理场仿真框架 (`snowball_author_stars`) |
| 🧱 现成积木 | **[FEniCS/dolfinx](https://github.com/FEniCS/dolfinx)** | ★1261 · C++ · LGPL-3.0 · 2026-11 | — | FEniCSx有限元求解库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[pdebench/PDEBench](https://github.com/pdebench/PDEBench)** | ★1240 · Python · NOASSERTION · 2026-03 · [⚠️无开源协议·仅限借鉴思路] | — | SciML偏微分方程评测基准 (`snowball_author_stars`) |
| 🧱 现成积木 | **[lululxvi/deeponet](https://github.com/lululxvi/deeponet)** | ★857 · Python · NOASSERTION · 2022-06 · [🕰️停更4.4年·注意依赖老化] [⚠️无开源协议·仅限借鉴思路] | — | DeepONet算子求解 (`snowball_author_stars`) |
| 🧱 现成积木 | **[tangency-labs/fieldcraft](https://github.com/tangency-labs/fieldcraft)** | ★769 · Rust · Apache-2.0 · 2026-11 | — | Rust全自动网格FEA求解器 (`gh_repo_direct`) |
| 🧱 现成积木 | **[google/FluidNet](https://github.com/google/FluidNet)** | ★754 · Lua · NOASSERTION · 2022-11 · [📦已归档完结] [🕰️停更4.1年·注意依赖老化] [⚠️无开源协议·仅限借鉴思路] | — | CNN加速欧拉流体仿真 (`snowball_author_stars`) |
| 🧱 现成积木 | **[kinnala/scikit-fem](https://github.com/kinnala/scikit-fem)** | ★682 · Python · BSD-3-Clause · 2026-11 | — | Python轻量有限元求解库 (`awesome_list`) |
| 🧱 现成积木 | **[tumaer/JAXFLUIDS](https://github.com/tumaer/JAXFLUIDS)** | ★677 · Python · NOASSERTION · 2026-08 · [⚠️无开源协议·仅限借鉴思路] [🔇极简/无README·靠源码体检] | — | JAX可微分CFD求解器 (`snowball_author_stars`) |
| 🧱 现成积木 | **[pyamg/pyamg](https://github.com/pyamg/pyamg)** | ★663 · Python · MIT · 2026-11 | — | 代数多重网格PDE求解器 (`snowball_author_stars`) |
| 🧱 现成积木 | **[dynamicslab/hydrogym](https://github.com/dynamicslab/hydrogym)** | ★578 · Python · MIT · 2026-11 | — | 流体动力学RL与CFD库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[ansys/pyfluent](https://github.com/ansys/pyfluent)** | ★552 · Python · MIT · 2026-11 · [🔇极简/无README·靠源码体检] | — | Ansys流体Py控制接口 (`snowball_author_stars`) |
| 🧱 现成积木 | **[gimli-org/pyGIMLi](https://github.com/gimli-org/pyGIMLi)** | ★524 · Python · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | 地球物理有限元反演库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[neuraloperator/Geo-FNO](https://github.com/neuraloperator/Geo-FNO)** | ★367 · Jupyter Notebook · MIT · 2026-04 | — | 几何感知FNO物理仿真 (`snowball_author_stars`) |
| 🧱 现成积木 | **[pymor/pymor](https://github.com/pymor/pymor)** | ★352 · Python · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | Python模型降阶PDE库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[ipc-sim/ipc-toolkit](https://github.com/ipc-sim/ipc-toolkit)** | ★341 · C++ · MIT · 2026-11 | — | 高精度物理接触碰撞库 (`awesome_list`) |
| 🧱 现成积木 | **[feelpp/feelpp](https://github.com/feelpp/feelpp)** | ★336 · C++ · LGPL-3.0 · 2026-11 · [🔇极简/无README·靠源码体检] | — | C++高阶有限元PDE库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[pmgbergen/porepy](https://github.com/pmgbergen/porepy)** | ★327 · Python · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] [🔇极简/无README·靠源码体检] | — | 裂隙多孔介质仿真库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[FennisRobert/EMerge](https://github.com/FennisRobert/EMerge)** | ★324 · Python · GPL-2.0 · 2026-11 · [⚖️GPL-2.0强传染协议] | — | Gmsh电磁场FEM求解器 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[febiosoftware/FEBio](https://github.com/febiosoftware/FEBio)** | ★298 · C++ · MIT · 2026-11 | — | 生物力学有限元求解器 (`awesome_list`) |
| 🧱 现成积木 | **[capytaine/capytaine](https://github.com/capytaine/capytaine)** | ★240 · Python · Apache-2.0 · 2026-11 | — | Python势流BEM求解器 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[camlab-ethz/TensorMesh](https://github.com/camlab-ethz/TensorMesh)** | ★238 · Python · Apache-2.0 · 2026-11 | — | PyTorch可微FEM基础库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[damogranlabs/classy_blocks](https://github.com/damogranlabs/classy_blocks)** | ★238 · Python · MIT · 2026-11 | — | OpenFOAM网格生成库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[gerlero/foamlib](https://github.com/gerlero/foamlib)** | ★238 · Python · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] | — | OpenFOAM异步接口库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[conservation-laws/ryujin](https://github.com/conservation-laws/ryujin)** | ★230 · C++ · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | 高性能有限元PDE求解器 (`snowball_author_stars`) |
| 🧱 现成积木 | **[simnibs/simnibs](https://github.com/simnibs/simnibs)** | ★212 · Python · GPL-3.0 · 2026-03 · [⚖️GPL-3.0强传染协议] | — | 脑刺激FEM与Gmsh仿真库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[fluiddyn/fluidfoam](https://github.com/fluiddyn/fluidfoam)** | ★201 · Python · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] [🔇极简/无README·靠源码体检] | — | OpenFOAM后处理库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[alasdairtran/fourierflow](https://github.com/alasdairtran/fourierflow)** | ★200 · Python · MIT · 2023-10 · [🕰️停更3.1年·注意依赖老化] | — | 因子化FNO流体力学仿真 (`snowball_author_stars`) |
| 🧱 现成积木 | **[kynema/kynema-sgf](https://github.com/kynema/kynema-sgf)** | ★191 · C++ · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | AMReX结构网格流体求解器 (`snowball_author_stars`) |
| 🧱 现成积木 | **[damask-multiphysics/DAMASK](https://github.com/damask-multiphysics/DAMASK)** | ★189 · Jupyter Notebook · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | 晶体塑性多物理场仿真库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[AndreWeiner/flowtorch](https://github.com/AndreWeiner/flowtorch)** | ★184 · Python · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] | — | OpenFOAM流场分析库 (`snowball_author_stars`) |
| 🧱 现成积木 | **[HelgeGehring/femwell](https://github.com/HelgeGehring/femwell)** | ★183 · Python · GPL-3.0 · 2026-05 · [⚖️GPL-3.0强传染协议] | — | 基于Gmsh光子热FEM求解库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[CALFEM/calfem-python](https://github.com/CALFEM/calfem-python)** | ★137 · Python · MIT · 2026-10 | — | CALFEM有限元与Gmsh (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[PINNeAPPle-Labs/PINNeAPPle](https://github.com/PINNeAPPle-Labs/PINNeAPPle)** | ★124 · Python · Apache-2.0 · 2026-11 | — | PINN物理求解与几何工具 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[barbagroup/PetIBM](https://github.com/barbagroup/PetIBM)** | ★120 · C++ · BSD-3-Clause · 2022-08 · [🕰️停更4.3年·注意依赖老化] | — | 分布式浸入边界CFD求解器 (`snowball_author_stars`) |
| 🧱 现成积木 | **[JWSound/boundary-lab](https://github.com/JWSound/boundary-lab)** | ★117 · Python · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] | — | 基于Gmsh声学迭代仿真工具 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[evalf/nutils](https://github.com/evalf/nutils)** | ★103 · Python · MIT · 2026-11 | — | Python有限元仿真框架 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[icepack/icepack](https://github.com/icepack/icepack)** | ★101 · Jupyter Notebook · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] | — | 冰川冰盖FEM仿真求解库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[OpenFUSIONToolkit/OpenFUSIONToolkit](https://github.com/OpenFUSIONToolkit/OpenFUSIONToolkit)** | ★96 · Jupyter Notebook · LGPL-3.0 · 2026-11 | — | 聚变FEM含Agent技能 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[Emmi-AI/anchored-branched-universal-physics-transformers](https://github.com/Emmi-AI/anchored-branched-universal-physics-transformers)** | ★89 · Jupyter Notebook · NOASSERTION · 2026-02 · [📦已归档完结] [⚠️无开源协议·仅限借鉴思路] | — | 通用物理场气动代理模型 (`snowball_author_stars`) |
| 🧱 现成积木 | **[scaomath/torch-cfd](https://github.com/scaomath/torch-cfd)** | ★88 · Python · Apache-2.0 · 2025-11 | — | 神经算子流体仿真框架 (`snowball_author_stars`) |
| 🧱 现成积木 | **[PaddlePaddle/PaddleCFD](https://github.com/PaddlePaddle/PaddleCFD)** | ★65 · Python · Apache-2.0 · 2026-11 | — | 飞桨CFD代理与优化工具库 (`snowball_author_stars`) |
| 🧱 现成积木 | **[NatLabRockies/BioReactorDesign](https://github.com/NatLabRockies/BioReactorDesign)** | ★51 · Liquid · BSD-3-Clause · 2026-10 | — | OpenFOAM反应器工具箱 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[AllinSim/JAX-AMR](https://github.com/AllinSim/JAX-AMR)** | ★39 · Python · MIT · 2026-07 | — | JAX自适应网格加密框架 (`snowball_author_stars`) |
| 🧱 现成积木 | **[lu-group/one-shot-pde](https://github.com/lu-group/one-shot-pde)** | ★33 · Jupyter Notebook · Apache-2.0 · 2025-11 | — | 单样本PDE算子迁移学习 (`snowball_author_stars`) |
| 🧱 现成积木 | **[iydon/petsc4foam](https://github.com/iydon/petsc4foam)** | ★31 · C++ · GPL-3.0 · 2023-09 · [🕰️停更3.2年·注意依赖老化] [⚖️GPL-3.0强传染协议] | — | PETSc加速FOAM求解 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[ixScience/fourier_neural_operator](https://github.com/ixScience/fourier_neural_operator)** | ★30 · Python · MIT · 2023-01 · [🕰️停更3.9年·注意依赖老化] | — | FNO算子PDE求解基线 (`snowball_author_stars`) |
| 🧱 现成积木 | **[Liangerty/COREFL-CPC](https://github.com/Liangerty/COREFL-CPC)** | ★24 · Cuda · Apache-2.0 · 2026-05 | — | CUDA可压缩反应流求解器 (`snowball_author_stars`) |
| 🧱 现成积木 | **[takaakiaoki/PyFoam](https://github.com/takaakiaoki/PyFoam)** | ★21 · Python · GPL-2.0 · 2015-04 · [🕰️停更11.6年·注意依赖老化] [⚖️GPL-2.0强传染协议] [🔇极简/无README·靠源码体检] | — | OpenFOAM自动化库 (`snowball_author_stars`) |
| 🧱 现成积木 | **[aschamarthi/Wave-Multiphase](https://github.com/aschamarthi/Wave-Multiphase)** | ★11 · Python · NoLicense · 2026-08 · [⚠️无开源协议·仅限借鉴思路] | — | GPU多相流CFD求解代码 (`snowball_author_stars`) |
| 🧱 现成积木 | **[aschamarthi/WA-CR-Warp](https://github.com/aschamarthi/WA-CR-Warp)** | ★8 · Python · Apache-2.0 · 2026-07 | — | Warp可压流CFD求解器 (`snowball_author_stars`) |
| 🧱 现成积木 | **[Shengfeng233/JAXFLUIDS](https://github.com/Shengfeng233/JAXFLUIDS)** | ★1 · Python · MIT · 2026-01 · [🔇极简/无README·靠源码体检] | — | 可微流体动力学CFD求解器 (`snowball_author_stars`) |

### 子任务 `S2`：分子动力学 / 量子化学 / 材料计算自动仿真 Agent（LAMMPS / VASP / GROMACS / ASE / DFT）
> 面向原子尺度模拟、第一性原理 DFT、分子动力学输入脚本自动编写、任务提交与轨迹分析的 AI4S Agent

| 角色 | 仓库 | 状态 / 排雷标 | 重点路径 / 本地检出 | 具体参考价值 & 捕获来源 |
| :--- | :--- | :--- | :--- | :--- |
| 🧩 局部模块 | **[JimLiu/science-skills](https://github.com/JimLiu/science-skills)** | ★232 · HTML · NoLicense · 2026-10 · [⚠️无开源协议·仅限借鉴思路] | — | 科研Skill与化学MCP集 (`snowball_author_stars`) |
| 🧩 局部模块 | **[Grenzlinie/MatTools](https://github.com/Grenzlinie/MatTools)** | ★19 · Roff · Apache-2.0 · 2025-09 | — | 材料科学工具Agent基准 (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[FonaTech/DFT_Skills](https://github.com/FonaTech/DFT_Skills)** | ★17 · Python · MIT · 2026-08 | — | DFT/VASP可复用技能包 (`gh_repo_direct`) |
| 🧩 局部模块 | **[chatmaterials/vasp-analysis](https://github.com/chatmaterials/vasp-analysis)** | ★4 · Python · MIT · 2026-03 | — | VASP后处理分析Skill (`gh_repo_direct`) |
| 🧩 局部模块 | **[matsunagalab/MDDataBench](https://github.com/matsunagalab/MDDataBench)** | ★3 · Python · MIT · 2026-11 | — | 分子动力学Agent评测集 (`gh_repo_direct`) |
| 🧩 局部模块 | **[chatmaterials/vasp-workflows](https://github.com/chatmaterials/vasp-workflows)** | ★1 · Python · MIT · 2026-03 | — | VASP工作流收敛Skill (`gh_repo_direct`) |
| 🧩 局部模块 | **[matsunagalab/MDPrepBench](https://github.com/matsunagalab/MDPrepBench)** | ★1 · Python · MIT · 2026-08 | — | MD前处理Agent评测集 (`gh_repo_direct`) |
| 🧩 局部模块 | **[Chenfan0206/hea-dataset](https://github.com/Chenfan0206/hea-dataset)** | ★0 · Python · NoLicense · 2026-05 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | — | 高熵合金数据与图谱提取 (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[InternScience/Agents-A1](https://github.com/InternScience/Agents-A1)** | ★610 · Python · Apache-2.0 · 2026-11 | — | 上海AI实验室科学智能体 (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[chiang-yuan/llamp](https://github.com/chiang-yuan/llamp)** | ★100 · Jupyter Notebook · NOASSERTION · 2025-11 · [⚠️无开源协议·仅限借鉴思路] | — | 材料科学多模态RAG智能体 (`hf_papers`) |
| 🔄 跨界同构 | **[K-Dense-AI/drug-discovery-agent-skills](https://github.com/K-Dense-AI/drug-discovery-agent-skills)** | ★60 · Python · MIT · 2026-11 | — | 药物与MD仿真Agent技能 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[lmqfly/AgentFold](https://github.com/lmqfly/AgentFold)** | ★16 · Python · NoLicense · 2026-08 · [⚠️无开源协议·仅限借鉴思路] | — | 自主蛋白折叠科研代理 (`hf_papers`) |
| 🔄 跨界同构 | **[leouofa/chemist-mcp](https://github.com/project-cinderblock/chemist-mcp)** | ★0 · TypeScript · MIT · 2026-11 · [🌱0星冷门] | — | 计算化学分子分析MCP (`pkg_npm`) |
| 🔄 跨界同构 | **[opensourcecodedesigner/local-protein-design-chassis](https://github.com/opensourcecodedesigner/local-protein-design-chassis)** | ★0 · Python · MIT · 2026-09 · [🌱0星冷门] | — | OpenMM蛋白动力学平台 (`gh_repo_direct`) |
| 🧱 现成积木 | **[materialsproject/pymatgen](https://github.com/materialsproject/pymatgen)** | ★2026 · Python · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | 材料计算与VASP核心基础库 (`pkg_pypi`) |
| 🧱 现成积木 | **[damask-multiphysics/DAMASK](https://github.com/damask-multiphysics/DAMASK)** | ★189 · Jupyter Notebook · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | 晶体塑性多物理场仿真库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[jacksund/simmate](https://github.com/jacksund/simmate)** | ★37 · Python · BSD-3-Clause · 2026-11 | — | 计算化学全栈工作流基础库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[atzberg/mlmod](https://github.com/atzberg/mlmod)** | ★10 · C++ · NOASSERTION · 2026-04 · [⚠️无开源协议·仅限借鉴思路] | — | LAMMPS机器学习接口 (`hf_papers`) |
| 🧱 现成积木 | **[jigonzalez930209/sci-form](https://github.com/jigonzalez930209/sci-form)** | ★4 · Rust · MIT · 2026-11 | — | Rust分子构象生成库 (`pkg_npm`) |
| 🧱 现成积木 | **[andeplane/lammps.js](https://github.com/andeplane/lammps.js)** | ★0 · C++ · GPL-2.0 · 2026-11 · [🌱0星冷门] [⚖️GPL-2.0强传染协议] | — | 浏览器端LAMMPS运行时 (`pkg_npm`) |

### 子任务 `S3`：通用 AI4Science 自动实验与计算仿真闭环框架
> 支持假设提出、仿真代码生成、沙箱执行、报错迭代修正与结果分析的跨学科科研计算 Agent 框架与评测基准

| 角色 | 仓库 | 状态 / 排雷标 | 重点路径 / 本地检出 | 具体参考价值 & 捕获来源 |
| :--- | :--- | :--- | :--- | :--- |
| 🧩 局部模块 | **[matlab/matlab-mcp-server](https://github.com/matlab/matlab-mcp-server)** | ★1892 · Go · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | MATLAB官方MCP服务 (`snowball_author_stars`) |
| 🧩 局部模块 | **[harbor-framework/terminal-bench-science](https://github.com/harbor-framework/terminal-bench-science)** | ★989 · Python · Apache-2.0 · 2026-11 | — | 科研工作流Agent评测集 (`snowball_author_stars`) |
| 🧩 局部模块 | **[JimLiu/science-skills](https://github.com/JimLiu/science-skills)** | ★232 · HTML · NoLicense · 2026-10 · [⚠️无开源协议·仅限借鉴思路] | — | 科研Skill与化学MCP集 (`snowball_author_stars`) |
| 🧩 局部模块 | **[llnl/paraview_mcp](https://github.com/llnl/paraview_mcp)** | ★74 · Python · BSD-3-Clause · 2026-04 | — | ParaView视觉后处理MCP (`gh_repo_cross`) |
| 🧩 局部模块 | **[NLR-Theseus/cfdllmbench](https://github.com/NLR-Theseus/cfdllmbench)** | ★49 · Python · BSD-3-Clause · 2026-10 | — | CFD/FOAM智能体评测集 (`snowball_author_stars`) |
| 🧩 局部模块 | **[FoamScience/OpenFOAM-Multi-Objective-Optimization](https://github.com/FoamScience/OpenFOAM-Multi-Objective-Optimization)** | ★26 · Python · NoLicense · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | OpenFOAM多目标优化 (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[svd-ai-lab/cae-bench](https://github.com/svd-ai-lab/cae-bench)** | ★7 · Python · Apache-2.0 · 2026-10 | — | 真实CAE软件Agent基准 (`snowball_author_stars`) |
| 🧩 局部模块 | **[OSEL-DAM/SimEval](https://github.com/OSEL-DAM/SimEval)** | ★6 · HTML · CC0-1.0 · 2026-10 | — | PDE仿真可信度验证集 (`awesome_list`) |
| 🧩 局部模块 | **[wuyueteng/TurboAgent-prompts](https://github.com/wuyueteng/TurboAgent-prompts)** | ★2 · ? · MIT · 2026-03 | — | 叶轮CFD/FEA提示词 (`gh_repo_direct`) |
| 🧩 局部模块 | **[scinumtools/snt-hub](https://github.com/scinumtools/snt-hub)** | ★1 · Python · MIT · 2026-10 | — | 仿真输入文件生成标准层 (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[karpathy/autoresearch](https://github.com/karpathy/autoresearch)** | ★100803 · Python · NoLicense · 2026-03 · [⚠️无开源协议·仅限借鉴思路] | — | 单卡自动科研实验闭环范式 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep)** | ★20135 · Python · MIT · 2026-11 | — | Skill驱动自动科研闭环 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[aiming-lab/AutoResearchClaw](https://github.com/aiming-lab/AutoResearchClaw)** | ★15011 · Python · MIT · 2026-08 | — | 全自动科研闭环多智能体 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs)** | ★14916 · TeX · MIT · 2026-10 | — | AI科研自动化Skill库 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[algorithmicsuperintelligence/openevolve](https://github.com/algorithmicsuperintelligence/openevolve)** | ★7894 · Python · Apache-2.0 · 2026-11 | — | 演化科学代码发现框架 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[NVlabs/SoL-Pi](https://github.com/NVlabs/SoL-Pi)** | ★3703 · TypeScript · MIT · 2026-11 | — | 自动科研循环Agent框架 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[ant-research/AntOmniEvo](https://github.com/ant-research/AntOmniEvo)** | ★1239 · Python · Apache-2.0 · 2026-11 | — | 自动演化优化多智能体框架 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[RUC-NLPIR/Arbor](https://github.com/RUC-NLPIR/Arbor)** | ★1158 · Python · Apache-2.0 · 2026-11 | — | 自主科研实验迭代Agent (`snowball_author_stars`) |
| 🔄 跨界同构 | **[Xiangyue-Zhang/auto-deep-researcher-24x7](https://github.com/Xiangyue-Zhang/auto-deep-researcher-24x7)** | ★1144 · Python · Apache-2.0 · 2026-06 | — | 24x7自动科研实验代理 (`hf_papers`) |
| 🔄 跨界同构 | **[1ove9/antenna-forge](https://github.com/1ove9/antenna-forge)** | ★1039 · Python · MIT · 2026-06 | — | 电磁FDTD求解器逆向闭环 (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[FrontisAI/OpenRSI](https://github.com/FrontisAI/OpenRSI)** | ★932 · Python · NOASSERTION · 2026-09 · [⚠️无开源协议·仅限借鉴思路] | — | 自进化AI实验闭环框架 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[KINGSTON-115/llm-pid-tuner](https://github.com/KINGSTON-115/llm-pid-tuner)** | ★919 · Python · MIT · 2026-11 | — | LLM闭环PID自动调参 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[AirsupHQ/machine-skill](https://github.com/AirsupHQ/machine-skill)** | ★767 · JavaScript · MIT · 2026-10 | — | 机械物理仿真Skill范式 (`snowball_author_stars, sourcegraph_code`) |
| 🔄 跨界同构 | **[usail-hkust/LLM-MM-Agent](https://github.com/usail-hkust/LLM-MM-Agent)** | ★709 · Python · GPL-3.0 · 2026-09 · [⚖️GPL-3.0强传染协议] | — | 数学建模全流程科研智能体 (`hf_papers, snowball_author_stars`) |
| 🔄 跨界同构 | **[InternScience/Agents-A1](https://github.com/InternScience/Agents-A1)** | ★610 · Python · Apache-2.0 · 2026-11 | — | 上海AI实验室科学智能体 (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[FBddcz/embodied-jev](https://github.com/FBddcz/embodied-jev)** | ★342 · Python · MIT · 2026-09 | — | MuJoCo仿真决策闭环台 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[NVlabs/cvdp_benchmark](https://github.com/NVlabs/cvdp_benchmark)** | ★267 · Python · Apache-2.0 · 2026-06 | — | 芯片仿真Agent评测基准 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[FusionBrainLab/gigaevo-core](https://github.com/FusionBrainLab/gigaevo-core)** | ★129 · Python · MIT · 2026-08 | — | LLM进化式程序自动迭代优化 (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[bwz96sco/or_llm_agent](https://github.com/bwz96sco/or_llm_agent)** | ★109 · Python · NoLicense · 2026-09 · [⚠️无开源协议·仅限借鉴思路] | — | 运筹优化建模求解MCP (`hf_papers`) |
| 🔄 跨界同构 | **[chiang-yuan/llamp](https://github.com/chiang-yuan/llamp)** | ★100 · Jupyter Notebook · NOASSERTION · 2025-11 · [⚠️无开源协议·仅限借鉴思路] | — | 材料科学多模态RAG智能体 (`hf_papers`) |
| 🔄 跨界同构 | **[Luoji-zju/Agents4PLC_release](https://github.com/Luoji-zju/Agents4PLC_release)** | ★88 · HTML · Apache-2.0 · 2026-08 | — | PLC生成与验证闭环Agent (`snowball_author_stars`) |
| 🔄 跨界同构 | **[AI4Science-WestlakeU/diffphycon](https://github.com/AI4Science-WestlakeU/diffphycon)** | ★52 · Jupyter Notebook · MIT · 2025-11 | — | 扩散模型物理仿真控制 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[EUCLID-code/EUCLID-hyperelasticity](https://github.com/EUCLID-code/EUCLID-hyperelasticity)** | ★32 · HTML · GPL-3.0 · 2025-02 · [⚖️GPL-3.0强传染协议] | — | FEM超弹性本构方程发现 (`awesome_list`) |
| 🔄 跨界同构 | **[SmartFlow-AI4CFD/SmartFlow](https://github.com/SmartFlow-AI4CFD/SmartFlow)** | ★28 · Python · GPL-3.0 · 2025-08 · [⚖️GPL-3.0强传染协议] | — | 求解器无关CFD强化学习耦合 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[lmqfly/AgentFold](https://github.com/lmqfly/AgentFold)** | ★16 · Python · NoLicense · 2026-08 · [⚠️无开源协议·仅限借鉴思路] | — | 自主蛋白折叠科研代理 (`hf_papers`) |
| 🔄 跨界同构 | **[PgUpDn/urban-cooling-agent](https://github.com/PgUpDn/urban-cooling-agent)** | ★5 · Python · NoLicense · 2026-04 · [⚠️无开源协议·仅限借鉴思路] | — | 城市微气候CFD智能体 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[grzanka/mlinpl2026-half-life-skills](https://github.com/grzanka/mlinpl2026-half-life-skills)** | ★3 · JavaScript · GPL-3.0 · 2026-10 · [⚖️GPL-3.0强传染协议] | — | Geant4仿真Skill (`gh_repo_direct`) |
| 🔄 跨界同构 | **[VITA-Group/VeriWorld](https://github.com/VITA-Group/VeriWorld)** | ★2 · Python · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | UE5三维物理验证基准 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[wenwenzheng-gif/absorbing-state-multi-agent-search](https://github.com/wenwenzheng-gif/absorbing-state-multi-agent-search)** | ★2 · Python · MIT · 2026-11 | — | AI4S多智能体搜索相变 (`arxiv_paper`) |
| 🔄 跨界同构 | **[adubusi/AI_Family](https://github.com/adubusi/AI_Family)** | ★1 · Python · MIT · 2026-05 | — | 建筑物理仿真多智能体 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[kamranghz/NemoForge](https://github.com/kamranghz/NemoForge)** | ★1 · Python · NoLicense · 2026-08 · [⚠️无开源协议·仅限借鉴思路] | — | LLM+PhysX物理修正 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[ThomasSchmiegelt/ema-motor-analysis](https://github.com/ThomasSchmiegelt/ema-motor-analysis)** | ★1 · Python · NOASSERTION · 2026-10 · [⚠️无开源协议·仅限借鉴思路] | — | 电机多物理场CAE编排流 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[abdul-basit-ai/Pyspice-Openfoam-agent](https://github.com/abdul-basit-ai/Pyspice-Openfoam-agent)** | ★0 · Python · MIT · 2026-10 · [🌱0星冷门] | — | SPICE与CFD协同优化 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[aimtyaem/matlab-simscape-transient-ai-classifier](https://github.com/aimtyaem/matlab-simscape-transient-ai-classifier)** | ★0 · MATLAB · NoLicense · 2026-07 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | — | Simscape流体仿真流 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[codesmirnov/simulacrum-mcp](https://github.com/codesmirnov/simulacrum-mcp)** | ★0 · Python · MIT · 2026-04 · [🌱0星冷门] | — | 系统动力学仿真MCP (`gh_repo_direct`) |
| 🔄 跨界同构 | **[JunhongZhuDev/sci-agent](https://github.com/JunhongZhuDev/sci-agent)** | ★0 · Python · MIT · 2026-10 · [🌱0星冷门] | — | CFD/FEM文献Agent (`gh_repo_direct`) |
| 🔄 跨界同构 | **[Kexin-Wang/CEST-Scout](https://github.com/Kexin-Wang/CEST-Scout)** | ★0 · HTML · MIT · 2026-10 · [🌱0星冷门] | — | MRI物理成像多智能体筛选 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[MJones235/llm-evacuation-sim](https://github.com/MJones235/llm-evacuation-sim)** | ★0 · Python · MIT · 2026-10 · [🌱0星冷门] | — | 行人物理与LLM耦合仿真 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[oney-erge/AgentGymnasium](https://github.com/oney-erge/AgentGymnasium)** | ★0 · Python · Apache-2.0 · 2026-11 · [🌱0星冷门] | — | 物理设计仿真闭环环境 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[Pamekitti/explainable-industrial-cooling-llm-agent](https://github.com/Pamekitti/explainable-industrial-cooling-llm-agent)** | ★0 · TypeScript · NoLicense · 2025-11 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | — | 物理仿真工业控制Agent (`gh_repo_direct`) |
| 🔄 跨界同构 | **[shizaishiwo323/nmr-agent](https://github.com/shizaishiwo323/nmr-agent)** | ★0 · Python · MIT · 2026-11 · [🌱0星冷门] | — | 岩土NMR仿真反演Agent (`gh_repo_direct`) |
| 🔄 跨界同构 | **[x12liu/LLM-Agent-driven-automatic-tuning-of-analog-circuits-SPICE-in-the-loop-](https://github.com/x12liu/LLM-Agent-driven-automatic-tuning-of-analog-circuits-SPICE-in-the-loop-)** | ★0 · Python · NoLicense · 2026-09 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | — | SPICE闭环调参Agent (`gh_repo_cross`) |
| 🧱 现成积木 | **[newton-physics/newton](https://github.com/newton-physics/newton)** | ★6016 · Python · Apache-2.0 · 2026-11 | — | Warp GPU物理仿真引擎 (`snowball_author_stars`) |
| 🧱 现成积木 | **[OpenModelica/OpenModelica](https://github.com/OpenModelica/OpenModelica)** | ★1506 · Modelica · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | Modelica系统仿真环境 (`snowball_author_stars`) |
| 🧱 现成积木 | **[PINNeAPPle-Labs/PINNeAPPle](https://github.com/PINNeAPPle-Labs/PINNeAPPle)** | ★124 · Python · Apache-2.0 · 2026-11 | — | PINN物理求解与几何工具 (`gh_code_fingerprint`) |

### 子任务 `S4`：仿真求解器 MCP / 自动网格与几何建模 / 跨界仿真编排积木
> 将 OpenFOAM、LAMMPS、COMSOL、FreeCAD、Gmsh、ParaView、SPICE、MuJoCo 等仿真引擎封装为 Agent Tool/MCP 或自动化流水线

| 角色 | 仓库 | 状态 / 排雷标 | 重点路径 / 本地检出 | 具体参考价值 & 捕获来源 |
| :--- | :--- | :--- | :--- | :--- |
| 🧩 局部模块 | **[tangency-labs/solidcraft](https://github.com/tangency-labs/solidcraft)** | ★19192 · Rust · Apache-2.0 · 2026-11 | — | Rust参数化CAD与MCP (`snowball_author_stars`) |
| 🧩 局部模块 | **[matlab/matlab-mcp-server](https://github.com/matlab/matlab-mcp-server)** | ★1892 · Go · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | MATLAB官方MCP服务 (`snowball_author_stars`) |
| 🧩 局部模块 | **[cadmpeg/cadmpeg](https://github.com/cadmpeg/cadmpeg)** | ★375 · Rust · Apache-2.0 · 2026-11 | — | 全格式CAD几何转换器 (`snowball_author_stars`) |
| 🧩 局部模块 | **[neka-nat/cad3dify](https://github.com/neka-nat/cad3dify)** | ★335 · Python · MIT · 2026-04 | — | VLM转3D CAD建模 (`snowball_author_stars`) |
| 🧩 局部模块 | **[svd-ai-lab/sim-cli](https://github.com/svd-ai-lab/sim-cli)** | ★257 · Python · Apache-2.0 · 2026-11 | — | CAE/CFD文件解析CLI (`snowball_author_stars, snowball_readme_link`) |
| 🧩 局部模块 | **[JimLiu/science-skills](https://github.com/JimLiu/science-skills)** | ★232 · HTML · NoLicense · 2026-10 · [⚠️无开源协议·仅限借鉴思路] | — | 科研Skill与化学MCP集 (`snowball_author_stars`) |
| 🧩 局部模块 | **[huggingface/cadgenbench](https://github.com/huggingface/cadgenbench)** | ★159 · Python · Apache-2.0 · 2026-10 | — | AI生成CAD模型评测基准 (`snowball_author_stars`) |
| 🧩 局部模块 | **[llnl/paraview_mcp](https://github.com/llnl/paraview_mcp)** | ★74 · Python · BSD-3-Clause · 2026-04 | — | ParaView视觉后处理MCP (`gh_repo_cross`) |
| 🧩 局部模块 | **[HenningScheufler/pybFoam](https://github.com/HenningScheufler/pybFoam)** | ★56 · C++ · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] | — | OpenFOAM的Py绑定 (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[AutodeskAILab/neuralCAD-Edit](https://github.com/AutodeskAILab/neuralCAD-Edit)** | ★39 · Python · MIT · 2026-04 | — | 多模态CAD编辑评测基准 (`snowball_author_stars`) |
| 🧩 局部模块 | **[kahilah/ct2foam](https://github.com/kahilah/ct2foam)** | ★36 · Python · NOASSERTION · 2026-09 · [⚠️无开源协议·仅限借鉴思路] | — | Cantera转FOAM工具 (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[FoamScience/foam-language-server](https://github.com/FoamScience/foam-language-server)** | ★33 · TypeScript · NoLicense · 2026-10 · [⚠️无开源协议·仅限借鉴思路] | — | OpenFOAM语法校验LSP (`pkg_npm`) |
| 🧩 局部模块 | **[FonaTech/DFT_Skills](https://github.com/FonaTech/DFT_Skills)** | ★17 · Python · MIT · 2026-08 | — | DFT/VASP可复用技能包 (`gh_repo_direct`) |
| 🧩 局部模块 | **[iydon/of.yaml](https://github.com/iydon/of.yaml)** | ★17 · Python · GPL-3.0 · 2023-08 · [🕰️停更3.2年·注意依赖老化] [⚖️GPL-3.0强传染协议] | — | YAML配置OpenFOAM (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[gerlero/styro](https://github.com/gerlero/styro)** | ★13 · Python · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] | — | OpenFOAM包管理器 (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[antonpogrebenko-public/rftools-mcp](https://github.com/antonpogrebenko-public/rftools-mcp)** | ★8 · TypeScript · MIT · 2026-11 | — | RF电子仿真MCP工具 (`pkg_npm`) |
| 🧩 局部模块 | **[svd-ai-lab/cae-bench](https://github.com/svd-ai-lab/cae-bench)** | ★7 · Python · Apache-2.0 · 2026-10 | — | 真实CAE软件Agent基准 (`snowball_author_stars`) |
| 🧩 局部模块 | **[monoxide-xen/microcap-mcp](https://github.com/monoxide-xen/microcap-mcp)** | ★5 · Python · MIT · 2026-07 | — | SPICE电路仿真无头MCP (`gh_repo_cross`) |
| 🧩 局部模块 | **[chatmaterials/vasp-analysis](https://github.com/chatmaterials/vasp-analysis)** | ★4 · Python · MIT · 2026-03 | — | VASP后处理分析Skill (`gh_repo_direct`) |
| 🧩 局部模块 | **[chatmaterials/vasp-workflows](https://github.com/chatmaterials/vasp-workflows)** | ★1 · Python · MIT · 2026-03 | — | VASP工作流收敛Skill (`gh_repo_direct`) |
| 🧩 局部模块 | **[scinumtools/snt-hub](https://github.com/scinumtools/snt-hub)** | ★1 · Python · MIT · 2026-10 | — | 仿真输入文件生成标准层 (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[DimensionLab/frontier-connectors](https://github.com/DimensionLab/frontier-connectors)** | ★0 · Python · Apache-2.0 · 2026-10 · [🌱0星冷门] | — | CFD求解器数据连接器 (`gh_code_fingerprint`) |
| 🧩 局部模块 | **[ignaciofuertecarrasco/turboai-agent](https://github.com/ignaciofuertecarrasco/turboai-agent)** | ★0 · Python · MIT · 2026-11 · [🌱0星冷门] | — | CFD与传热MCP服务端 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[HKUDS/CLI-Anything](https://github.com/HKUDS/CLI-Anything)** | ★68423 · Python · Apache-2.0 · 2026-11 | — | 桌面软件Agent化CLI框架 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[The-OpenROAD-Project/OpenROAD](https://github.com/The-OpenROAD-Project/OpenROAD)** | ★3335 · Verilog · BSD-3-Clause · 2026-11 | — | 含Skill的EDA物理流程 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[AirsupHQ/machine-skill](https://github.com/AirsupHQ/machine-skill)** | ★767 · JavaScript · MIT · 2026-10 | — | 机械物理仿真Skill范式 (`snowball_author_stars, sourcegraph_code`) |
| 🔄 跨界同构 | **[qiskit-community/qiskit-metal](https://github.com/qiskit-community/qiskit-metal)** | ★438 · Python · Apache-2.0 · 2026-11 | — | 量子芯片设计与FEM栈 (`gh_code_fingerprint`) |
| 🔄 跨界同构 | **[FBddcz/embodied-jev](https://github.com/FBddcz/embodied-jev)** | ★342 · Python · MIT · 2026-09 | — | MuJoCo仿真决策闭环台 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[NVlabs/cvdp_benchmark](https://github.com/NVlabs/cvdp_benchmark)** | ★267 · Python · Apache-2.0 · 2026-06 | — | 芯片仿真Agent评测基准 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[bwz96sco/or_llm_agent](https://github.com/bwz96sco/or_llm_agent)** | ★109 · Python · NoLicense · 2026-09 · [⚠️无开源协议·仅限借鉴思路] | — | 运筹优化建模求解MCP (`hf_papers`) |
| 🔄 跨界同构 | **[Eason-Li-AIS/DrafterBench](https://github.com/Eason-Li-AIS/DrafterBench)** | ★60 · Python · MIT · 2026-08 | — | 工程图纸LLM修改基准 (`hf_papers`) |
| 🔄 跨界同构 | **[K-Dense-AI/drug-discovery-agent-skills](https://github.com/K-Dense-AI/drug-discovery-agent-skills)** | ★60 · Python · MIT · 2026-11 | — | 药物与MD仿真Agent技能 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[anonymous22666aaai/SLDPRT-NET](https://github.com/anonymous22666aaai/SLDPRT-NET)** | ★4 · Python · NoLicense · 2025-08 · [⚠️无开源协议·仅限借鉴思路] | — | VLM生成CAD零件 (`snowball_author_stars`) |
| 🔄 跨界同构 | **[Valpatel/cad-agent](https://github.com/Valpatel/cad-agent)** | ★4 · Python · MIT · 2026-11 | — | 自改进参数化CAD智能体 (`gh_issues`) |
| 🔄 跨界同构 | **[grzanka/mlinpl2026-half-life-skills](https://github.com/grzanka/mlinpl2026-half-life-skills)** | ★3 · JavaScript · GPL-3.0 · 2026-10 · [⚖️GPL-3.0强传染协议] | — | Geant4仿真Skill (`gh_repo_direct`) |
| 🔄 跨界同构 | **[zhaoliuxin926-ux/tpms-explorer](https://github.com/zhaoliuxin926-ux/tpms-explorer)** | ★1 · TypeScript · MIT · 2026-11 | — | 晶格逆向设计CAE工作台 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[abdul-basit-ai/Pyspice-Openfoam-agent](https://github.com/abdul-basit-ai/Pyspice-Openfoam-agent)** | ★0 · Python · MIT · 2026-10 · [🌱0星冷门] | — | SPICE与CFD协同优化 (`gh_repo_direct`) |
| 🔄 跨界同构 | **[codesmirnov/simulacrum-mcp](https://github.com/codesmirnov/simulacrum-mcp)** | ★0 · Python · MIT · 2026-04 · [🌱0星冷门] | — | 系统动力学仿真MCP (`gh_repo_direct`) |
| 🔄 跨界同构 | **[colin-live/mcp_webots](https://github.com/colin-live/mcp_webots)** | ★0 · Python · Apache-2.0 · 2026-11 · [🌱0星冷门] | — | Webots物理仿真MCP (`gh_repo_direct`) |
| 🔄 跨界同构 | **[leouofa/chemist-mcp](https://github.com/project-cinderblock/chemist-mcp)** | ★0 · TypeScript · MIT · 2026-11 · [🌱0星冷门] | — | 计算化学分子分析MCP (`pkg_npm`) |
| 🔄 跨界同构 | **[x12liu/LLM-Agent-driven-automatic-tuning-of-analog-circuits-SPICE-in-the-loop-](https://github.com/x12liu/LLM-Agent-driven-automatic-tuning-of-analog-circuits-SPICE-in-the-loop-)** | ★0 · Python · NoLicense · 2026-09 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | — | SPICE闭环调参Agent (`gh_repo_cross`) |
| 🧱 现成积木 | **[newton-physics/newton](https://github.com/newton-physics/newton)** | ★6016 · Python · Apache-2.0 · 2026-11 | — | Warp GPU物理仿真引擎 (`snowball_author_stars`) |
| 🧱 现成积木 | **[FreeCAD/FreeCAD-library](https://github.com/FreeCAD/FreeCAD-library)** | ★2098 · HTML · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | FreeCAD工程零件库 (`snowball_author_stars`) |
| 🧱 现成积木 | **[OpenModelica/OpenModelica](https://github.com/OpenModelica/OpenModelica)** | ★1506 · Modelica · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | Modelica系统仿真环境 (`snowball_author_stars`) |
| 🧱 现成积木 | **[nschloe/pygmsh](https://github.com/nschloe/pygmsh)** | ★977 · Python · GPL-3.0 · 2023-10 · [🕰️停更3.2年·注意依赖老化] [⚖️GPL-3.0强传染协议] | — | Python版Gmsh网格生成库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[rundiwu/DeepCAD](https://github.com/rundiwu/DeepCAD)** | ★843 · Python · MIT · 2024-04 · [🕰️停更2.6年·注意依赖老化] | — | 参数化CAD生成模型库 (`snowball_author_stars`) |
| 🧱 现成积木 | **[tangency-labs/fieldcraft](https://github.com/tangency-labs/fieldcraft)** | ★769 · Rust · Apache-2.0 · 2026-11 | — | Rust全自动网格FEA求解器 (`gh_repo_direct`) |
| 🧱 现成积木 | **[ansys/pyfluent](https://github.com/ansys/pyfluent)** | ★552 · Python · MIT · 2026-11 · [🔇极简/无README·靠源码体检] | — | Ansys流体Py控制接口 (`snowball_author_stars`) |
| 🧱 现成积木 | **[gimli-org/pyGIMLi](https://github.com/gimli-org/pyGIMLi)** | ★524 · Python · NOASSERTION · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | — | 地球物理有限元反演库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[PrincetonLIPS/SketchGraphs](https://github.com/PrincetonLIPS/SketchGraphs)** | ★497 · Python · MIT · 2021-08 · [🕰️停更5.3年·注意依赖老化] | — | 千万级CAD几何草图库 (`snowball_author_stars`) |
| 🧱 现成积木 | **[FennisRobert/EMerge](https://github.com/FennisRobert/EMerge)** | ★324 · Python · GPL-2.0 · 2026-11 · [⚖️GPL-2.0强传染协议] | — | Gmsh电磁场FEM求解器 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[camlab-ethz/TensorMesh](https://github.com/camlab-ethz/TensorMesh)** | ★238 · Python · Apache-2.0 · 2026-11 | — | PyTorch可微FEM基础库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[damogranlabs/classy_blocks](https://github.com/damogranlabs/classy_blocks)** | ★238 · Python · MIT · 2026-11 | — | OpenFOAM网格生成库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[gerlero/foamlib](https://github.com/gerlero/foamlib)** | ★238 · Python · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] | — | OpenFOAM异步接口库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[simnibs/simnibs](https://github.com/simnibs/simnibs)** | ★212 · Python · GPL-3.0 · 2026-03 · [⚖️GPL-3.0强传染协议] | — | 脑刺激FEM与Gmsh仿真库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[fluiddyn/fluidfoam](https://github.com/fluiddyn/fluidfoam)** | ★201 · Python · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] [🔇极简/无README·靠源码体检] | — | OpenFOAM后处理库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[HelgeGehring/femwell](https://github.com/HelgeGehring/femwell)** | ★183 · Python · GPL-3.0 · 2026-05 · [⚖️GPL-3.0强传染协议] | — | 基于Gmsh光子热FEM求解库 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[gumyr/cq_warehouse](https://github.com/gumyr/cq_warehouse)** | ★157 · Python · Apache-2.0 · 2026-10 | — | CadQuery参数零件库 (`snowball_author_stars`) |
| 🧱 现成积木 | **[CALFEM/calfem-python](https://github.com/CALFEM/calfem-python)** | ★137 · Python · MIT · 2026-10 | — | CALFEM有限元与Gmsh (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[JWSound/boundary-lab](https://github.com/JWSound/boundary-lab)** | ★117 · Python · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] | — | 基于Gmsh声学迭代仿真工具 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[OpenFUSIONToolkit/OpenFUSIONToolkit](https://github.com/OpenFUSIONToolkit/OpenFUSIONToolkit)** | ★96 · Jupyter Notebook · LGPL-3.0 · 2026-11 | — | 聚变FEM含Agent技能 (`gh_code_fingerprint`) |
| 🧱 现成积木 | **[Thingi10K/Thingi10K](https://github.com/Thingi10K/Thingi10K)** | ★86 · Python · Apache-2.0 · 2026-08 | — | 3D网格与FEM模型数据集 (`snowball_author_stars`) |
| 🧱 现成积木 | **[AllinSim/JAX-AMR](https://github.com/AllinSim/JAX-AMR)** | ★39 · Python · MIT · 2026-07 | — | JAX自适应网格加密框架 (`snowball_author_stars`) |
| 🧱 现成积木 | **[eelab-dev/EEcircuit-engine](https://github.com/eelab-dev/EEcircuit-engine)** | ★18 · TypeScript · MIT · 2026-11 | — | ngspice电路仿真引擎 (`pkg_npm`) |
| 🧱 现成积木 | **[andeplane/lammps.js](https://github.com/andeplane/lammps.js)** | ★0 · C++ · GPL-2.0 · 2026-11 · [🌱0星冷门] [⚖️GPL-2.0强传染协议] | — | 浏览器端LAMMPS运行时 (`pkg_npm`) |

## 三、 📚 长尾合格备查台账（Qualified Backup · 共 42 个）

<details>
<summary>展开查看全部 42 个经大模型确认合格的次级/长尾参考仓库（零丢弃）</summary>

| 仓库 | 状态 / 排雷标 | 关联子任务 | 参考说明 |
| :--- | :--- | :--- | :--- |
| **[Companion-Inc/feynman](https://github.com/Companion-Inc/feynman)** | ★10160 · TypeScript · MIT · 2026-11 | S3 | The open source AI research agent. |
| **[ai4s-research/awesome-ai-for-science](https://github.com/ai4s-research/awesome-ai-for-science)** | ★2127 · ? · MIT · 2026-11 | S3 | A curated list of awesome AI tools, libraries, papers, datasets, and frameworks that accelerate scientific discovery — from physics and chemistry to biology, materials, and beyond. |
| **[Ceyron/machine-learning-and-simulation](https://github.com/Ceyron/machine-learning-and-simulation)** | ★1213 · Jupyter Notebook · MIT · 2026-05 | S1 | All the handwritten notes 📝 and source code files 🖥️ used in my YouTube Videos on Machine Learning & Simulation (https://www.youtube.com/channel/UCh0P7KwJhuQ4vrzc3IRuw4Q) |
| **[NVlabs/FourCastNet](https://github.com/NVlabs/FourCastNet)** | ★708 · Python · NOASSERTION · 2023-10 · [🕰️停更3.2年·注意依赖老化] [⚠️无开源协议·仅限借鉴思路] | S1 | Initial public release of code, data, and model weights for FourCastNet |
| **[AndreWeiner/ml-cfd-lecture](https://github.com/AndreWeiner/ml-cfd-lecture)** | ★486 · Python · GPL-3.0 · 2026-11 · [⚖️GPL-3.0强传染协议] | S1 | Lecture material for machine learning applied to computational fluid mechanics |
| **[WillDreamer/Awesome-AI4CFD](https://github.com/WillDreamer/Awesome-AI4CFD)** | ★376 · ? · NoLicense · 2025-06 · [⚠️无开源协议·仅限借鉴思路] | S1 | Recent Advances on Machine Learning for Computational Fluid Dynamics: A Survey |
| **[tpaviot/pythonocc-demos](https://github.com/tpaviot/pythonocc-demos)** | ★317 · Jupyter Notebook · NoLicense · 2026-10 · [⚠️无开源协议·仅限借鉴思路] | S4 | Examples and demos for the pythonocc CAD package |
| **[ur-whitelab/LLMs-in-science](https://github.com/ur-whitelab/LLMs-in-science)** | ★300 · ? · NoLicense · 2025-01 · [⚠️无开源协议·仅限借鉴思路] | S2, S3 |  |
| **[Ninagawa123/URDF_kitchen](https://github.com/Ninagawa123/URDF_kitchen)** | ★250 · Python · NOASSERTION · 2026-10 · [⚠️无开源协议·仅限借鉴思路] | S4 | URDF build helper tools |
| **[Shengfeng233/PINN-for-NS-equation](https://github.com/Shengfeng233/PINN-for-NS-equation)** | ★214 · Python · NoLicense · 2024-04 · [🕰️停更2.6年·注意依赖老化] [⚠️无开源协议·仅限借鉴思路] | S1 | A pytorch implementaion of physics informed neural networks for two dimensional NS equation |
| **[siemens/industrialbenchmark](https://github.com/siemens/industrialbenchmark)** | ★152 · Java · Apache-2.0 · 2026-03 · [🔇极简/无README·靠源码体检] | S3 | Industrial Benchmark |
| **[PrincetonUniversity/STELLOPT](https://github.com/PrincetonUniversity/STELLOPT)** | ★129 · Fortran · MIT · 2026-11 | S1 | This is the GitHub repository for STELLOPT, the state-of-the-art stellarator optimization code. |
| **[ufz/ogs](https://github.com/ufz/ogs)** | ★127 · C++ · BSD-3-Clause · 2026-11 | S1 | DO NOT USE THIS REPO! Migrated to https://gitlab.opengeosys.org/ogs/ogs! |
| **[tum-pbs/ConFIG](https://github.com/tum-pbs/ConFIG)** | ★126 · Python · MIT · 2026-06 | S1 | [ICLR2025 Spotlight] Official implementation of Conflict-Free Inverse Gradients Method |
| **[intell-sci-comput/PSE](https://github.com/intell-sci-comput/PSE)** | ★122 · Python · MIT · 2026-05 | S3 | Official PyTorch implementation of PSE/PSRN: Fast and efficient symbolic expression discovery through parallelized symbolic enumeration. Evaluates millions of expressions simultaneously on GPU with automated subtree reuse. |
| **[lizhihao2022/Awesome-AI4PDE](https://github.com/lizhihao2022/Awesome-AI4PDE)** | ★122 · ? · CC0-1.0 · 2025-04 | S1 | Awesome AI4PDE is a curated list of resources and literature focusing on the intersection of Artificial Intelligence and Partial Differential Equations (PDEs). |
| **[Jesusbill/code-aster-examples](https://github.com/Jesusbill/code-aster-examples)** | ★100 · Jupyter Notebook · NOASSERTION · 2022-05 · [🕰️停更4.6年·注意依赖老化] [⚠️无开源协议·仅限借鉴思路] | S1 | A number of examples for Code_Aster and Salome_Meca |
| **[Shengfeng233/PINN-for-turbulence](https://github.com/Shengfeng233/PINN-for-turbulence)** | ★100 · Python · MIT · 2024-04 · [🕰️停更2.7年·注意依赖老化] | S1 | A pytorch implementation of several approaches using PINN to slove turbulent flow |
| **[Langford-H/Basilisk-Documentation](https://github.com/Langford-H/Basilisk-Documentation)** | ★73 · TeX · NoLicense · 2025-11 · [⚠️无开源协议·仅限借鉴思路] | S1 | This is Basilisk Documentation written by Haochen Huang for beginners and advanced users. |
| **[lzy12301/S3GM](https://github.com/lzy12301/S3GM)** | ★71 · Jupyter Notebook · MIT · 2025-04 · [🔇极简/无README·靠源码体检] | S1 | Source code for paper "Learning spatiotemporal dynamics with a pretrained generative model" in Nature Machine Intelligence |
| **[idealab-isu/Slice-100K](https://github.com/idealab-isu/Slice-100K)** | ★62 · Python · MIT · 2026-03 | S4 | First multimodal dataset of over 100,000 G-code files, tessellated CAD models, LVIS categories, and STL renderings |
| **[OpenFOAM/ICengines](https://github.com/OpenFOAM/ICengines)** | ★42 · C++ · NoLicense · 2026-10 · [⚠️无开源协议·仅限借鉴思路] | S1 | Internal combustion engines example cases |
| **[boss-monkey/Detonation_Toolbox](https://github.com/boss-monkey/Detonation_Toolbox)** | ★36 · MATLAB · NoLicense · 2025-07 · [⚠️无开源协议·仅限借鉴思路] [🔇极简/无README·靠源码体检] | S1 |  |
| **[Shengfeng233/PINN-MPI](https://github.com/Shengfeng233/PINN-MPI)** | ★36 · Python · MIT · 2024-04 · [🕰️停更2.6年·注意依赖老化] | S1 | parallel PINNs; RANS equations; spatiotemporal parallel; PINNs |
| **[Zan-AA/OMesh-Generator](https://github.com/Zan-AA/OMesh-Generator)** | ★36 · Python · NoLicense · 2023-07 · [🕰️停更3.4年·注意依赖老化] [⚠️无开源协议·仅限借鉴思路] | S4 | A python script for generating 2D Euler-type O-mesh (NACA0012 airfoil) |
| **[martenlienen/generative-turbulence](https://github.com/martenlienen/generative-turbulence)** | ★34 · Python · MIT · 2026-08 | S1 | Generative turbulence model TurbDiff as proposed in "From Zero to Turbulence: Generative Modeling for 3D Flow Simulation", ICLR 2024 |
| **[cvi2snt/CPTSketchGraphs](https://github.com/cvi2snt/CPTSketchGraphs)** | ★18 · Jupyter Notebook · NoLicense · 2024-11 · [⚠️无开源协议·仅限借鉴思路] | S4 | A dataset of 80 millon constraint preserving transformations of CAD sketches |
| **[RichardZJM/lammps-mtp-kokkos](https://github.com/RichardZJM/lammps-mtp-kokkos)** | ★17 · C++ · MIT · 2025-11 | S2 | Kokkos implementation of the MTP in LAMMPS for GPU acceleration |
| **[AMReX-FHD/LBMeX](https://github.com/AMReX-FHD/LBMeX)** | ★16 · Jupyter Notebook · NOASSERTION · 2025-01 · [⚠️无开源协议·仅限借鉴思路] | S1 | Lattice Boltzmann methods using the AMReX software framework |
| **[nuwan-d/MLIP_LiNbO3_VASP_LAMMPS](https://github.com/nuwan-d/MLIP_LiNbO3_VASP_LAMMPS)** | ★16 · MATLAB · NoLicense · 2026-07 · [⚠️无开源协议·仅限借鉴思路] | S2 | Development of DFT-trained machine-learning interatomic potentials for lithium niobate, with applications to large-scale MD simulations in LAMMPS |
| **[dcc-mcp/dcc-mcp-zbrush](https://github.com/dcc-mcp/dcc-mcp-zbrush)** | ★12 · Python · MIT · 2026-11 | S4 | Pre-alpha ZBrush MCP adapter for AI agents to inspect high-poly meshes and subtools, manage brushes, and export OBJ assets through the DCC-MCP gateway using the official Python SDK. |
| **[SeemSeam/DeePoly](https://github.com/SeemSeam/DeePoly)** | ★12 · Python · NoLicense · 2026-04 · [⚠️无开源协议·仅限借鉴思路] | S1 | High-order accuracy Neural Network framework for function approximation and PDE solving |
| **[Shengfeng233/2D-Poisson-Equation](https://github.com/Shengfeng233/2D-Poisson-Equation)** | ★6 · Python · NoLicense · 2023-03 · [🕰️停更3.8年·注意依赖老化] [⚠️无开源协议·仅限借鉴思路] | S1 | solve 2D poisson equation with LU-SGS method. The boundary condition is periodic |
| **[SourabhX16/AstroHelix](https://github.com/SourabhX16/AstroHelix)** | ★4 · Python · NoLicense · 2026-11 · [⚠️无开源协议·仅限借鉴思路] | S3 | Astro Helix: software simulation of autonomous satellite collision avoidance. Five LLM agents (Scout, Analyst, Planner, Safety, Ops Brief) call a Python physics engine to find debris close approaches, compute collision probability, plan a safe burn and report. FastAPI + LangGraph backend, Next.js 3D dashboard. Simulation only. |
| **[Shengfeng233/HFM](https://github.com/Shengfeng233/HFM)** | ★2 · Python · MIT · 2020-05 · [🕰️停更6.5年·注意依赖老化] | S1 | Hidden Fluid Mechanics |
| **[AI4ChemS/ChemUnityQA](https://github.com/AI4ChemS/ChemUnityQA)** | ★1 · Jupyter Notebook · NoLicense · 2025-09 · [⚠️无开源协议·仅限借鉴思路] | S2 | LLM Hackathon for Materials and Chemistry 2025 |
| **[im-rk/CrucibleAI-Backend](https://github.com/im-rk/CrucibleAI-Backend)** | ★0 · Python · NoLicense · 2026-10 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | S2, S3 |  |
| **[MacCracken/rasayan](https://github.com/MacCracken/rasayan)** | ★0 · Rust · GPL-3.0 · 2026-11 · [🌱0星冷门] [⚖️GPL-3.0强传染协议] | S2, S4 | Biochemistry |
| **[mohamedkhaledezz167-creator/Analog-Circuit-Design-Agentic-AI](https://github.com/mohamedkhaledezz167-creator/Analog-Circuit-Design-Agentic-AI)** | ★0 · ? · NoLicense · 2026-08 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | S3, S4 | An Agentic AI pipeline for automated GF-180nm analog design. It replaces blind SPICE sweeps with a 3-stage architecture: LLM-guided gm/ID initial sizing, Genetic Algorithm optimization, and heuristic AI fine-tuning. By treating circuits as math functions, it slashes simulation bottlenecks and mimics a Senior Analog Designer's workflow. |
| **[navidofek-cmyk/Vibe_Agentic_coding_robot_dreams_course_tasks](https://github.com/navidofek-cmyk/Vibe_Agentic_coding_robot_dreams_course_tasks)** | ★0 · C · NoLicense · 2026-05 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | S1 |  |
| **[VasanthSaravanann/MARL_DT](https://github.com/VasanthSaravanann/MARL_DT)** | ★0 · Jupyter Notebook · NoLicense · 2026-05 · [🌱0星冷门] [⚠️无开源协议·仅限借鉴思路] | S3 | A comparative research framework for manufacturing optimization using AI-powered Digital Twins, Multi-Agent Reinforcement Learning (MARL), and physics-informed modeling. Includes simulation of traditional vs AI-driven workflows, KPI analysis, anomaly generation, and agentic reasoning using LLMs. |
| **[x9m/JANP-DJTLED-GPU](https://github.com/x9m/JANP-DJTLED-GPU)** | ★0 · Python · MIT · 2026-11 · [🌱0星冷门] | S1 | Explicit dynamic finite element solvers (DJTLED with average nodal pressure) for nearly incompressible soft tissue, on the CPU (OpenMP) and the GPU (CUDA). |

</details>

## 四、 📊 召回通道贡献与增量深挖审计

| 召回通道 | 捕获独立仓库数 | 最终入选高价值参考数 |
| :--- | :---: | :---: |
| `snowball_author_stars` | 356 | 100 |
| `gh_code_fingerprint` | 93 | 71 |
| `gh_repo_direct` | 80 | 72 |
| `hf_papers` | 23 | 20 |
| `pkg_npm` | 21 | 7 |
| `host_search_web` | 16 | 16 |
| `pkg_go` | 16 | 0 |
| `arxiv_paper` | 10 | 5 |
| `awesome_list` | 9 | 7 |
| `gh_issues` | 9 | 1 |
| `pkg_crates` | 9 | 1 |
| `snowball_readme_link` | 7 | 2 |
| `gh_repo_cross` | 5 | 5 |
| `pkg_pypi` | 3 | 1 |
| `snowball_active_fork` | 3 | 3 |
| `sourcegraph_code` | 2 | 1 |
| `hn_story` | 1 | 1 |
| `snowball_readme_related` | 1 | 1 |

- **硬红线剔除明细**：`unavailable`: 4, `empty_shell`: 3
- **增量定向追击指令**：如需排除已审阅仓库、以特定种子继续深挖某一子任务，可运行：
  ```bash
  gh-ref pursue --session ai4s-auto-sim-v1 --subtask st1 --seeds owner/repo
  ```
