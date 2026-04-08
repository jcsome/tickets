"""
将证件照的蓝色背景替换为红色背景。
用法: python change_bg_color.py <input_image> [output_image]
"""

import sys
import cv2
import numpy as np


def change_blue_bg_to_red(input_path, output_path):
    img = cv2.imread(input_path)
    if img is None:
        print(f"错误: 无法读取图片 {input_path}")
        sys.exit(1)

    # 转换到 HSV 色彩空间
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # 蓝色背景的 HSV 范围
    lower_blue = np.array([100, 80, 80])
    upper_blue = np.array([130, 255, 255])

    # 创建蓝色区域的掩膜
    mask = cv2.inRange(hsv, lower_blue, upper_blue)

    # 对掩膜进行形态学操作，去除噪点并平滑边缘
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=3)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)

    # 用高斯模糊平滑掩膜边缘，实现自然过渡
    mask_blur = cv2.GaussianBlur(mask, (7, 7), 0)
    alpha = mask_blur.astype(np.float32) / 255.0

    # 红色背景 (BGR格式)
    red_bg = np.full_like(img, (0, 0, 220), dtype=np.uint8)

    # 使用 alpha 混合，在蓝色区域替换为红色
    alpha_3ch = np.stack([alpha] * 3, axis=-1)
    result = (red_bg * alpha_3ch + img * (1 - alpha_3ch)).astype(np.uint8)

    cv2.imwrite(output_path, result)
    print(f"完成! 输出已保存到: {output_path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python change_bg_color.py <输入图片> [输出图片]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else input_path.rsplit(".", 1)[0] + "_red." + input_path.rsplit(".", 1)[1]

    change_blue_bg_to_red(input_path, output_path)
