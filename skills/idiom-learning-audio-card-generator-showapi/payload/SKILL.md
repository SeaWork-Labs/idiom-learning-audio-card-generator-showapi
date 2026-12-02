---
name: idiom-learning-audio-card-generator-showapi
description: 根据输入的成语、年龄段和画面比例，生成包含适龄化成语释义、配图（画面中央包含中文成语大字）和缓慢朗读音频的儿童成语学习卡片；适用于儿童成语教育、亲子共学卡片制作、多模态教育内容生成、幼儿园/小学语文辅助教学场景
dependency:
  python: []
---

# 儿童成语学习卡片（读音版）

## 任务目标
- 根据输入的成语、年龄段和画面比例，一键生成"适龄释义 + 配图 + 缓慢朗读音频"三位一体的儿童成语学习卡片
- 具备成语意图解析、儿童安全审查、释义适龄化改写、配图提示词生成、文生图、TTS缓慢朗读音频生成能力
- 触发场景：儿童成语教学、亲子共学卡片制作、多模态教育素材生成、幼儿园及小学语文辅助教学

## API信息
- 技能名称：儿童成语学习卡片（读音版）
- 工作流编码：idiom-learning-card-generator
- flow_id：6a44c6833c51f2a84f0077fc
- 接口编码：3508
- 异步任务执行地址：`POST https://route.showapi.com/flow/execute/6a44c6833c51f2a84f0077fc?appKey={你的AppKey}&mode=async`
- 异步任务查询地址：`GET https://route.showapi.com/flow/task/query/{task_id}?appKey={你的AppKey}`
- 请求格式：JSON；鉴权方式：所有请求 URL 查询参数携带 `appKey`
- 单次调用预估费用：0.28（含模型推理价格，以平台实际计费为准）

## 能力组成

### 能力流程描述
本技能由 7 个步骤串行 + 并行组成，完整链路如下：
1. **成语意图解析与安全审查**：接收用户输入的成语（idiom），解析成语意图、识别核心教育概念，并对原始典故中的不良元素（如暴力、说教式惩罚场景）进行儿童安全审查与转化，输出安全故事素材（safe_story_material）、核心概念（core_concept）与安全转化记录（safety_transformations）。
2. **成语释义适龄化改写**：依据目标年龄段（age_group：3-4岁启蒙 / 5-7岁基础 / 8-10岁进阶），将安全故事素材与核心概念改写为适龄成语故事，同时产出故事关键词（story_keywords）与TTS朗读节奏指引（speech_pacing_guide，含语速比例）。
3. **成语配图提示词生成**：融合目标年龄段画风、安全故事素材、故事关键词与中文文字渲染约束，生成专业配图提示词（image_prompt）及文字渲染兜底建议（text_rendering_guidance）。
4. **启动成语配图生成任务**：将配图提示词与画面比例（image_ratio）提交文生图API，启动配图生成异步任务。
5. **轮询配图生成状态**：以5秒间隔、最长600秒超时轮询配图任务状态，直至任务状态为 SUCCEEDED，取回配图URL。
6. **启动成语缓慢朗读音频生成任务**：以 glm-tts 模型、tongtong 音色、按适龄化改写输出的语速比例，将成语提交TTS音频API，启动音频生成异步任务。
7. **轮询音频生成状态**：以5秒间隔、最长300秒超时轮询音频任务状态，直至任务状态为 SUCCEEDED，取回音频URL。

数据流转方式：步骤1→2→3 串行传递上下文（安全素材/核心概念/关键词/语速指引）；步骤4→5（配图）与步骤6→7（音频）为两条并行分支；最终聚合为完整学习卡片输出（卡片标题、成语、年龄段、适龄故事、核心概念、配图URL、音频URL、画面比例、安全转化记录、文字渲染兜底建议）。

### 技能能力组成流程图
官方流程图快照：

![技能能力组成流程图](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a44c6833c51f2a84f0077fc/snapshot/flow_chart/13e0b1e9fa.jpg?t=1783303613)

文本可渲染流程图：

```mermaid
flowchart TD
    A[用户输入<br/>idiom: 成语<br/>age_group: 年龄段<br/>image_ratio: 画面比例] --> B[Step1 成语意图解析与安全审查<br/>输出: safe_story_material / core_concept / safety_transformations]
    B --> C[Step2 成语释义适龄化改写<br/>输出: age_adapted_story / story_keywords / speech_pacing_guide]
    C --> D[Step3 成语配图提示词生成<br/>输出: image_prompt / text_rendering_guidance]
    C --> F[Step6 启动成语缓慢朗读音频生成任务<br/>glm-tts / voice=tongtong / 语速按适龄指引]
    D --> E[Step4 启动成语配图生成任务<br/>文生图API / aspect_ratio=image_ratio]
    E --> G[Step5 轮询配图生成状态<br/>间隔5s / 超时600s / 直至SUCCEEDED]
    F --> H[Step7 轮询音频生成状态<br/>间隔5s / 超时300s / 直至SUCCEEDED]
    G --> I[聚合输出: 儿童成语学习卡片<br/>card_title / idiom_story / core_concept<br/>idiom_image_url / idiom_audio_url<br/>safety_transformations / text_rendering_fallback_suggestion]
    H --> I
```

## 入参说明
| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|
| idiom | string | 是 | - | 要学习的4字标准中文成语，如"守株待兔"、"杀鸡儆猴" |
| age_group | string | 是 | 5-7岁 | 学习对象年龄段标签，决定释义深度与画风：3-4岁(启蒙)、5-7岁(基础)、8-10岁(进阶) |
| image_ratio | string | 是 | 1:1 | 生成配图的画面宽高比，可选值：1:1、3:4、4:3、16:9、9:16 |

## 出参说明
| 字段名 | 类型 | 说明 |
|---|---|---|
| card_title | string | 学习卡片标题，格式：[成语]-[年龄段]学习卡 |
| idiom | string | 学习的4字成语 |
| age_group | string | 目标年龄段 |
| idiom_story | string(markdown) | 经过安全审查和适龄化改写后的成语故事，适合目标年龄段儿童阅读 |
| core_concept | string | 成语的核心教育概念（如因果关系、规则意识、坚持等） |
| idiom_image_url | string(url) | 生成的成语配图URL，画面中央包含中文成语大字 |
| idiom_audio_url | string(url) | 生成的成语缓慢朗读音频URL |
| image_ratio_actual | string | 实际使用的画面比例 |
| safety_transformations | array | 原始典故不良元素的安全转化记录列表（original_element / transformed_to / transformation_reason） |
| text_rendering_fallback_suggestion | string | 中文文字渲染兜底建议：若生图结果中文字缺失/错字，建议在代码层使用PIL/OpenCV将成语4字叠加渲染至配图空白区域 |

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
  - 代码中优先通过环境变量 `SHOWAPI_APP_KEY` 读取，未设置时则交互式输入
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6a44c6833c51f2a84f0077fc"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现图片与音频内容。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   收集要学习的4字成语（idiom，必填）、学习对象年龄段（age_group，默认5-7岁）、配图画面比例（image_ratio，默认1:1）。

2. **异步提交生成任务**
   调用脚本异步执行学习卡片生成任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例：
   ```bash
   python scripts/execute_task.py --idiom "守株待兔" --age-group "5-7岁" --image-ratio "1:1" --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```
4. 等待结果完成
   必须轮询直到完成。

5. **结果解析与落地应用**
   提取卡片标题、适龄成语故事、核心教育概念、配图URL、朗读音频URL等基础信息，结合安全转化记录与文字渲染兜底建议完善学习卡片。

6. 生成html页面
   生成一个简单的html页面来融合返回的主要信息，特别是图片（`<img>` 嵌入配图）与音频（`<audio>` 嵌入朗读音频）。

## 使用示例
### 示例1：幼儿启蒙成语卡（3-4岁）
- 输入：idiom="守株待兔"，age_group="3-4岁"，image_ratio="1:1"
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：启蒙级短句成语故事+1:1卡通配图+缓慢朗读音频
- 配置要点：3-4岁启蒙画风更卡通、句子更短；1:1比例适合卡片打印/屏幕展示

### 示例2：小学低年级基础学习卡（5-7岁）
- 输入：idiom="杀鸡儆猴"，age_group="5-7岁"，image_ratio="3:4"
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：基础释义故事+配图（画面中央含成语大字）+朗读音频+安全转化记录
- 配置要点：默认年龄组；3:4竖版比例适合手机端亲子共读

### 示例3：小学高年级进阶故事卡（8-10岁）
- 输入：idiom="画蛇添足"，age_group="8-10岁"，image_ratio="16:9"
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：进阶深度释义+横版配图+朗读音频
- 配置要点：8-10岁可承载更完整的典故逻辑；16:9适合课堂课件/横屏展示

## 生成效果示例
### 描述
本技能运行后输出一张完整的儿童成语学习卡片数据，包含：
- **卡片标题**（card_title）：格式为"[成语]-[年龄段]学习卡"，如"守株待兔-5-7岁学习卡"
- **适龄成语故事**（idiom_story）：Markdown 格式文本，经儿童安全审查与适龄化改写，句子长度与用词深度匹配目标年龄段
- **核心教育概念**（core_concept）：成语传达的教育主旨，如"不劳而获不可取，收获要靠自己努力"
- **成语配图**（idiom_image_url）：与年龄段画风匹配的插画，画面中央包含中文成语大字
- **缓慢朗读音频**（idiom_audio_url）：tongtong 音色、按适龄语速指引生成的成语朗读音频
- **安全转化记录**（safety_transformations）：典故不良元素的转化明细（原始元素/转化后内容/转化原因）
- **文字渲染兜底建议**（text_rendering_fallback_suggestion）：生图文字异常时的代码层处理建议

可视化呈现方式：建议以 HTML 卡片页形式展示，配图以 `<img>` 嵌入、朗读音频以 `<audio>` 嵌入，便于家长/教师直接预览使用。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

![儿童成语学习卡片效果示例1](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a44c6833c51f2a84f0077fc/snapshot/caseImgs/1108ecf56f.png?t=1782893965)

![儿童成语学习卡片效果示例2](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a44c6833c51f2a84f0077fc/snapshot/caseImgs/b92c1b5480.png?t=1782893965)

![儿童成语学习卡片效果示例3](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a44c6833c51f2a84f0077fc/snapshot/caseImgs/0e0695fb1f.png?t=1782893966)

接口返回的 JSON 数据实际形态示例（以"守株待兔-5-7岁"为例）：

```json
{
  "card_title": "守株待兔-5-7岁学习卡",
  "idiom": "守株待兔",
  "age_group": "5-7岁",
  "idiom_story": "## 守株待兔的故事\n\n从前，有一个农夫在田里干活。忽然，一只兔子飞快地跑过来，一不小心撞在树桩上，晕倒了。农夫捡起兔子，高高兴兴地回家了。\n\n从那天起，农夫再也不种田了。他天天坐在树桩旁边，等着再有兔子跑来撞上去。可是，再也没有兔子来，田里的庄稼也都荒芜了。\n\n小朋友，天上不会掉馅饼哦，好东西要靠自己的双手努力争取！",
  "core_concept": "不劳而获不可取，收获要靠自己主动努力",
  "idiom_image_url": "https://example.oss.showapi.com/idiom_card_shouzhudaitu.png",
  "idiom_audio_url": "https://example.oss.showapi.com/idiom_audio_shouzhudaitu.wav",
  "image_ratio_actual": "1:1",
  "safety_transformations": [
    {
      "original_element": "农夫因不再耕作而挨饿受困的负面惩罚结局",
      "transformed_to": "庄稼荒芜、没有收获的自然结果",
      "transformation_reason": "将说教式惩罚场景转化为温和的因果关系逻辑，适合儿童理解"
    }
  ],
  "text_rendering_fallback_suggestion": "若生图结果中'守株待兔'四字缺失或出现错字，建议在代码层使用PIL/OpenCV将成语4字以大号字体叠加渲染至配图中央空白区域"
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交儿童成语学习卡片生成任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "card_title": "守株待兔-5-7岁学习卡",
    "idiom": "守株待兔",
    "age_group": "5-7岁",
    "idiom_story": "适龄化改写后的成语故事文本（Markdown格式）",
    "core_concept": "成语的核心教育概念",
    "idiom_image_url": "成语配图URL，画面中央包含中文成语大字",
    "idiom_audio_url": "成语缓慢朗读音频URL",
    "image_ratio_actual": "1:1",
    "safety_transformations": [
      {
        "original_element": "原始不良元素",
        "transformed_to": "转化后安全内容",
        "transformation_reason": "转化原因"
      }
    ],
    "text_rendering_fallback_suggestion": "若生图结果中文字缺失/错字，建议在代码层使用PIL/OpenCV将成语4字叠加渲染至配图空白区域"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 异常说明
1. **凭证缺失/为空**：脚本抛出 `ValueError`，提示配置 SHOWAPI_APP_KEY 环境变量或交互式输入有效 AppKey。
2. **HTTP 请求错误（4xx/5xx）**：抛出"HTTP请求失败"异常，包含状态码与原因（如 AppKey 无效、参数非法）。
3. **业务错误（showapi_res_code != 0）**：抛出"API错误"异常，包含 showapi_res_error 中的具体错误信息。
4. **网络超时**：execute_task 请求超时60秒、query_task 请求超时30秒，超时后抛出请求异常，可重试。
5. **轮询超时**：配图生成最长600秒、音频生成最长300秒仍未完成，则对应任务判定失败，需重新提交生成任务。

## 注意事项
1. idiom 为必填项，须为4字标准中文成语（如"守株待兔"、"杀鸡儆猴"）。
2. age_group 必填，可选 3-4岁（启蒙）、5-7岁（基础）、8-10岁（进阶），默认5-7岁；年龄段决定释义深度与画风。
3. image_ratio 必填，可选 1:1、3:4、4:3、16:9、9:16，默认1:1。
4. 所有任务**强制异步执行**，不支持同步模式。
5. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
6. 成语原始典故中的不良元素会被安全审查自动转化为适合儿童的内容，转化明细在 safety_transformations 中返回，可用于向家长/教师说明改写逻辑。
7. 若生图结果中成语文字缺失/出现错字，可参考 text_rendering_fallback_suggestion，在代码层使用 PIL/OpenCV 将成语4字叠加渲染至配图空白区域。
8. 单次调用预估费用约 0.28（含模型推理价格），实际以平台计费为准。
9. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。