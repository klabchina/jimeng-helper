import click
import os
from pathlib import Path
from jimeng_helper.transparent import make_background_transparent


@click.group()
def cli():
    """集梦 AI 帮助工具"""
    pass


@cli.command("bg-transparent")
@click.argument("directory", type=click.Path(exists=True, file_okay=False, resolve_path=True))
@click.option("--threshold", "-t", default=30, show_default=True,
              help="白色容差阈值 (0-255)，值越大，越多接近白色的像素会被判定为白色")
def bg_transparent(directory: str, threshold: int):
    """将目录中所有 PNG 图片的纯白色背景透明化。

    DIRECTORY: 包含 PNG 图片的目录路径
    """
    dir_path = Path(directory)
    output_dir = dir_path / "output"
    output_dir.mkdir(exist_ok=True)

    png_files = sorted(dir_path.glob("*.png"))

    if not png_files:
        click.echo(f"目录中未找到 PNG 文件: {directory}")
        return

    click.echo(f"找到 {len(png_files)} 个 PNG 文件，开始处理...")
    click.echo(f"输出目录: {output_dir}")
    click.echo(f"白色容差阈值: {threshold}")
    click.echo("---")

    for i, png_file in enumerate(png_files, 1):
        output_path = output_dir / png_file.name
        click.echo(f"[{i}/{len(png_files)}] 处理: {png_file.name} ... ", nl=False)
        try:
            make_background_transparent(str(png_file), str(output_path), threshold=threshold)
            click.echo("完成")
        except Exception as e:
            click.echo(f"失败: {e}")

    click.echo("---")
    click.echo("全部处理完成！")


if __name__ == "__main__":
    cli()
