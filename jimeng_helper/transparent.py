"""图片白色背景智能透明化模块。

算法：从图片四角启动 flood-fill 扩散，将与边缘连通的白色（含容差）区域
标记为背景并置为透明。只影响从边缘可达的白色连通区域，不会误伤前景中的白色。
"""

import numpy as np
from PIL import Image
from collections import deque


def _is_white(pixel: np.ndarray, threshold: int) -> bool:
    """判断像素是否为白色（含容差）。"""
    return bool(np.all(pixel[:3] >= (255 - threshold)))


def make_background_transparent(
    input_path: str,
    output_path: str,
    threshold: int = 30,
) -> None:
    """将图片中从边缘连通的白色背景区域透明化。

    使用 flood-fill 从图片四条边的所有白色像素向内扩散，
    将连通的白色区域全部置为透明，保留前景中的白色不受影响。

    Args:
        input_path: 输入图片路径
        output_path: 输出图片路径
        threshold: 白色容差 (0-255)，默认 30
    """
    img = Image.open(input_path).convert("RGBA")
    pixels = np.array(img)
    height, width = pixels.shape[:2]

    # 访问标记矩阵
    visited = np.zeros((height, width), dtype=bool)
    # 背景标记矩阵
    is_background = np.zeros((height, width), dtype=bool)

    # BFS 队列：从四条边上所有白色像素开始扩散
    queue = deque()

    # 收集四条边上的白色像素作为种子点
    for x in range(width):
        for y in [0, height - 1]:
            if _is_white(pixels[y, x], threshold):
                queue.append((y, x))
                visited[y, x] = True
    for y in range(1, height - 1):
        for x in [0, width - 1]:
            if not visited[y, x] and _is_white(pixels[y, x], threshold):
                queue.append((y, x))
                visited[y, x] = True

    # 8 方向邻居
    directions = [(-1, -1), (-1, 0), (-1, 1),
                  (0, -1),           (0, 1),
                  (1, -1),  (1, 0),  (1, 1)]

    # BFS 扩散
    while queue:
        cy, cx = queue.popleft()
        is_background[cy, cx] = True

        for dy, dx in directions:
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < height and 0 <= nx < width and not visited[ny, nx]:
                visited[ny, nx] = True
                if _is_white(pixels[ny, nx], threshold):
                    queue.append((ny, nx))

    # 将背景像素的 alpha 通道设为 0（透明）
    pixels[is_background, 3] = 0

    # 对边缘像素做抗锯齿平滑：背景与前景交界处半透明过渡
    _antialias_edges(pixels, is_background, threshold)

    result = Image.fromarray(pixels, "RGBA")
    result.save(output_path, "PNG")


def _antialias_edges(
    pixels: np.ndarray,
    is_background: np.ndarray,
    threshold: int,
) -> None:
    """对背景与前景的边界做抗锯齿处理，实现平滑过渡。

    对于非背景像素，如果其 8 邻域中有背景像素，则根据邻域中
    背景像素的比例降低该像素的不透明度，实现自然的边缘过渡。
    """
    height, width = is_background.shape

    # 计算每个像素周围 8 邻域中背景像素的数量
    bg_count = np.zeros((height, width), dtype=np.float32)
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            if dy == 0 and dx == 0:
                continue
            # 平移 is_background 并累加
            y_start = max(0, dy)
            y_end = min(height, height + dy)
            x_start = max(0, dx)
            x_end = min(width, width + dx)

            src_y_start = max(0, -dy)
            src_y_end = min(height, height - dy)
            src_x_start = max(0, -dx)
            src_x_end = min(width, width - dx)

            bg_count[y_start:y_end, x_start:x_end] += is_background[src_y_start:src_y_end, src_x_start:src_x_end]

    # 找出边缘前景像素（非背景，但邻域中有背景）
    edge_mask = (~is_background) & (bg_count > 0)

    # 根据邻域中背景像素占比调整 alpha 值
    # 背景邻居越多，alpha 越低
    bg_ratio = bg_count / 8.0
    alpha_factor = 1.0 - (bg_ratio * 0.5)  # 最多降低 50% 不透明度

    edge_pixels = edge_mask & (pixels[:, :, 3] > 0)
    pixels[edge_pixels, 3] = (pixels[edge_pixels, 3] * alpha_factor[edge_pixels]).astype(np.uint8)
