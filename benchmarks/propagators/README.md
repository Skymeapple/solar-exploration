# 轨道/仿真工具实测对比

测试日期：2026-12-25。机器：4 核 CPU，15 GB 内存，**无 GPU**。

## 结论速览

| 工具 | 能否实测 | 精度结论 | 速度结论 | 适合本项目吗 |
|---|---|---|---|---|
| **TensorOrbit**（TensorWorld） | ❌ 没有公开代码、模型或 API（GitHub / PyPI / Hugging Face 都查不到） | 无法验证 | 无法验证 | 不适合。它是机器人抓取仿真，不是轨道力学 |
| **CUDAjectory**（ESA） | ❌ 未公开 | 无法验证 | 无法验证 | — |
| **astrograd**（ESA） | ❌ 找不到公开源码 | 无法验证 | 无法验证 | — |
| **jaxsgp4** | ✅ | FP64 与参考 C++ SGP4 一致（差约 1e-5 m）；FP32 在 14 天时中位误差约 650 m、90% 分位约 1.6 km；**深空轨道算错但不报错** | CPU 上比单线程 C++ 快约 10 倍（用了 4 核） | 只能做近地卫星（TLE），不能用于火星任务 |
| **Tensorgator** | ✅（GPU kernel 在 CUDA 模拟器中验证） | 只有长期 J2 项，**输入必须是平均根数**；用对时近地轨道 7 天误差约 1.5–6.5 km，高偏心率轨道 50–100 km；MU 常数非标准，每天多偏约 0.4 km | CPU 上与 jaxsgp4 同一量级 | 只能做地球轨道，适合星座覆盖这类粗算 |

两家工具 README 里的 GPU 速度数字（jaxsgp4 在 A100 上 3.8 ms、Tensorgator kernel 约 5 ms）**这次没有复现**，因为机器上没有 GPU。

## 测试设计

"真值"的来源：

- **SGP4 类（jaxsgp4）**：以 Vallado 的 C++ SGP4（`python-sgp4` 2.27）为参考。它是 SGP4 的标准实现，自带官方验证集 `SGP4-VER.TLE`。
- **J2 解析模型（Tensorgator）**：用 DOP853 数值积分完整的 J2 引力场作为基准（rtol 1e-12），常数与 Tensorgator 完全一致，所以测出来的只是模型本身的误差。基准自身的能量守恒漂移为 2e-12 到 2e-10，可以当真值用。

| 脚本 | 内容 |
|---|---|
| `t1_sgp4_accuracy.py [--x64]` | jaxsgp4 对比 C++ SGP4：2000 颗 Starlink 推算 14 天，外加 Vallado 验证集的 33 个算例 |
| `t2_tensorgator_physics.py` | Tensorgator 对比精确 J2 积分：5 类轨道 × 7 天，两种输入方式，以及 MU 常数的影响 |
| `t3_tensorgator_gpu_kernel.py` | Tensorgator 的 float32 CUDA kernel 对比它的 float64 CPU 路径（在 numba CUDA 模拟器中运行） |
| `t3b_phase_fma.py` | 解释上一项为什么在模拟器里误差偏大（见下文 FMA 一节） |
| `t4_cpu_throughput.py` | 9341 颗 Starlink × 1000 步的 CPU 吞吐量；Tensorgator 与 SGP4 在同一批 TLE 上的差距 |
| `make_figures.py` | 生成 `results/` 下的图 |

结果原始数据在 `results/*.json`。复现方法：

```bash
pip install -r requirements.txt   # 然后按文件里的注释装两个库的源码
python t1_sgp4_accuracy.py && python t1_sgp4_accuracy.py --x64
python t2_tensorgator_physics.py
python t3_tensorgator_gpu_kernel.py && python t3b_phase_fma.py
python t4_cpu_throughput.py && python make_figures.py
```

## 1. jaxsgp4

**近地轨道（Starlink，2000 颗）与 C++ 参考的位置差：**

| 时刻 | FP32 中位 | FP32 最大 | FP64 最大 |
|---|---|---|---|
| 历元 | 2.5 m | 11 m | 7e-6 m |
| 1 天 | 43 m | 219 m | 7e-6 m |
| 7 天 | 296 m | 2.7 km | 9e-6 m |
| 14 天 | 622 m | 10.6 km* | 4e-5 m |

\* 最差的几颗是 B* 拖曳系数异常大、14 天时模型高度已经掉到 64–185 km 的卫星，等于已经再入。剔除后，14 天的 90% 分位约 1.6 km，99% 分位约 2.6 km。

![](results/fig1_jaxsgp4_fp32.png)

- **FP64：已验证，与参考实现完全一致**（README 说约 1 μm，实测最大 40 μm）。
- **FP32：README 说"两周内低于 1 km"，这只对中位数成立。** 约 10% 的卫星超过 1.6 km。不过 SGP4 模型本身每天就有约 1 km 的误差，FP32 带来的误差相比之下仍然较小。
- **深空轨道（周期 ≥ 225 分钟）还没有实现，而且不会报错。** Vallado 验证集里有 24 个深空算例，其中 22 个误差大于 1 km，错误码却全是 0（典型误差 10–160 km，个别达到 15 万 km）。README 虽然写了"只支持近地"，但调用方拿不到任何错误信号。如果使用，**必须在调用前自己按周期过滤。**
- 错误码与 C++ 有极少量不一致（2000 × 202 个点中 30 处），全部出现在已再入的卫星上：C++ 报 1（偏心率越界），jax 报 6（低于地表）。

## 2. Tensorgator

它的模型是**解析的长期 J2**：平均根数随时间线性漂移，不含短周期项、高阶带谐项、阻力、日月引力。

**对比精确 J2 积分，7 天内的最大位置误差：**

| 轨道 | A. 直接输入瞬时根数：1 圈 / 1 天 / 7 天 | B. 拟合平均根数（模型能达到的下限）：1 天 / 7 天 |
|---|---|---|
| ISS 型 400 km | 14 / 161 / 1072 km | 1.8 / 1.9 km |
| Starlink 550 km | 44 / 659 / 4533 km | 1.4 / 1.5 km |
| SSO 800 km | 55 / 608 / 4211 km | 5.8 / 6.5 km |
| GTO | 2083 / 4136 / 23652 km | 15 / 98 km |
| Molniya | 3160 / 6188 / 28406 km | 6.9 / 50 km |

![](results/fig2_tensorgator_floor.png)

- **最大的坑是输入根数的类型。** 把状态向量换算出来的瞬时根数直接喂进去，半长轴会差几公里，沿迹方向每天漂移 160–660 km。文档没有说明输入必须是**平均根数**。用对了的话，近地圆轨道的误差稳定在 1.5–6.5 km（主要是短周期项），高偏心率轨道 7 天会涨到 50–100 km。
- **MU 常数不标准。** 代码里是 3.98600937e14 m³/s²，WGS-84/EGM96 标准值是 3.986004418e14，相对差 1.2e-6。实测造成的误差是 **1 天约 0.4 km，7 天约 2.9–3.8 km**，与手算一致（Δn/n = ½·ΔMU/MU）。
- **和 SGP4 放在同一批 Starlink TLE 上比**（先按 SGP4 的平均运动匹配好半长轴）：历元差约 12 km（SGP4 的短周期项），1 天中位差约 12 km，3 天约 18 km，7 天约 77 km（90% 分位 1400 km，主要是阻力，Tensorgator 不建模阻力）。

### GPU kernel 与 FMA

- 把 kernel 改成 float64 后，结果与 CPU 路径**逐位一致**，说明 kernel 逻辑正确。
- 在 CUDA 模拟器里跑 float32，30 天最大误差约 900 m，远大于 README 说的 27 m。原因已经查明：kernel 对平均近点角做 Cody-Waite 规约时，`p - k·2π_hi` 必须被编译成一次 FMA 才精确。真 GPU 的编译器通常会自动合并成 FMA，模拟器不会。`t3b_phase_fma.py` 用 numpy 复现了这一步：**合并时 30 天误差 0.01 m，不合并时 438 m。**
- 所以 README 的 27 m 在 FMA 合并开启的前提下是可信的，但这个精度**依赖编译器隐式行为**：代码对这个函数写了 `fastmath=False`，却又依赖合并。这次没有 GPU，无法在真机上确认。

## 3. CPU 吞吐量

9341 颗 Starlink × 1000 步（一天），共 934 万个位置，取 3 次中的最好成绩：

| 实现 | 用时 | 百万位置/秒 |
|---|---|---|
| python-sgp4（Vallado C++，单线程） | 4.29 s | 2.2 |
| jaxsgp4 FP32（XLA CPU，4 核） | 0.43 s | 21.5 |
| Tensorgator CPU（numba，4 核） | 0.48 s | 19.4 |

SGP4 比 J2 解析模型多算阻力和更多摄动项，所以这不是同一种计算的竞赛。jaxsgp4 相对 C++ 的约 10 倍里，有一部分只是多核带来的。

## 4. 对本项目（火星及太阳系任务）的意义

实测的两个工具**都只能算地球轨道**：jaxsgp4 只做近地 TLE，Tensorgator 的地球常数写死在代码里。它们在本项目里能用的地方，只有近地停泊轨道或星座这类粗算。日心转移和行星际轨道需要 n 体积分，以 JPL Horizons 星历（`ssd.jpl.nasa.gov`，本环境可以访问）为基准来验证。本测试里的 DOP853 基准积分器可以作为起点。
