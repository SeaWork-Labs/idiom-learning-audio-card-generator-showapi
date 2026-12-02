#!/usr/bin/env python3
"""
儿童成语学习卡片（读音版） - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --idiom "守株待兔"

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse


def execute_task(
    idiom: str,
    age_group: str = "5-7岁",
    image_ratio: str = "1:1",
    mode: str = "sync"
) -> dict:
    """
    执行儿童成语学习卡片生成任务

    Args:
        idiom: 要学习的4字标准中文成语（必填），如"守株待兔"、"杀鸡儆猴"
        age_group: 学习对象年龄段标签，可选 3-4岁(启蒙)、5-7岁(基础)、8-10岁(进阶)，默认5-7岁
        image_ratio: 生成配图的画面宽高比，可选 1:1、3:4、4:3、16:9、9:16，默认1:1
        mode: 调用模式 async 或 sync

    Returns:
        dict: 包含 showapi_res_body、showapi_res_code 等字段的响应
    """
    # 1. 参数预校验与清洗
    idiom = (idiom or "").strip()
    if not idiom:
        raise ValueError("idiom 不能为空，请传入4字标准中文成语，如：守株待兔")
    if len(idiom) != 4:
        print(f"提示：输入的成语 '{idiom}' 不是4个字，建议使用标准四字成语。")

    age_group = (age_group or "").strip()
    if age_group not in ("3-4岁", "5-7岁", "8-10岁"):
        raise ValueError("age_group 仅支持：3-4岁、5-7岁、8-10岁")

    image_ratio = (image_ratio or "").strip()
    if image_ratio not in ("1:1", "3:4", "4:3", "16:9", "9:16"):
        raise ValueError("image_ratio 仅支持：1:1、3:4、4:3、16:9、9:16")

    # 2. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 3. 构建请求
    url = "https://route.showapi.com/flow/execute/6a44c6833c51f2a84f0077fc"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体
    payload = {
        "idiom": idiom,
        "age_group": age_group,
        "image_ratio": image_ratio
    }

    # 4. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 5. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 6. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="儿童成语学习卡片（读音版） - 执行任务")
    parser.add_argument("--idiom", "-i", required=True, help="要学习的4字标准中文成语，如：守株待兔")
    parser.add_argument("--age-group", "-g", default="5-7岁", choices=["3-4岁", "5-7岁", "8-10岁"], help="学习对象年龄段，默认5-7岁")
    parser.add_argument("--image-ratio", "-r", default="1:1", choices=["1:1", "3:4", "4:3", "16:9", "9:16"], help="配图宽高比，默认1:1")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="sync", help="使用异步模式")

    args = parser.parse_args()

    result = execute_task(
        idiom=args.idiom,
        age_group=args.age_group,
        image_ratio=args.image_ratio,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()