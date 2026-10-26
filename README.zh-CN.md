# img2epub

[English](README.md) | **简体中文**

`img2epub` 是一个将图片集合打包为 EPUB 的命令行小工具。它读取 `.i2e` 配置文件，用该文件控制元数据、章节、图片顺序、封面和输出文件名。

## 功能

- 从一个或多个图片目录生成 EPUB。
- 通过纯文本配置创建章节并控制图片顺序。
- 设置标识符、标题、语言、作者、封面和输出文件名。
- 未配置封面时自动使用第一张图片。
- 通过生成的样式表实现整页图片布局。

## 环境要求

- Python 3
- `EbookLib==0.20.0`
- `lxml`
- `six`

所有依赖均列在 `requirements.txt` 中。

## 安装

```bash
git clone https://github.com/xyz-522/img2epub.git
cd img2epub
python3 -m pip install -r requirements.txt
```

## 快速开始

```bash
# 1. 创建目录并将图片复制进去
mkdir -p books/demo

# 2. 生成可编辑的配置模板
python3 img2epub.py t books/demo

# 3. 删除默认的 >cover 占位行，然后生成 EPUB
python3 img2epub.py g books/demo
```

默认情况下，电子书会输出到 `books/demo/result.epub`。

## 使用方法

| 命令 | 说明 |
| --- | --- |
| `python3 img2epub.py h` | 显示帮助。 |
| `python3 img2epub.py t [路径 ...]` | 创建模板：目录路径生成 `.i2e`，文件路径则直接作为模板文件名。 |
| `python3 img2epub.py g [路径 ...]` | 生成 EPUB：目录路径读取其中的 `.i2e`，文件路径则直接作为配置文件。 |

如果不指定路径，则使用 `./`。支持一次处理多个路径，各路径独立处理。`t` 遇到已有模板时会跳过并警告；父目录不存在时也会跳过并警告。重复指向同一模板文件的路径只处理一次。`g` 遇到缺失或无效的配置文件时会跳过并警告。

## 配置（`.i2e`）

`.i2e` 是存放在图片目录中的逐行配置文件。

### 元数据

元数据行以 `>` 开头：

```ini
>identifier my-book
>title My Book
>language en
>author Jane Doe
>author John Doe
>filename my-book.epub
>cover covers/front.jpg
```

| 键 | 说明 |
| --- | --- |
| `identifier` | 电子书标识符。 |
| `title` | 电子书标题。 |
| `language` | 语言代码，例如 `en` 或 `zh-CN`。 |
| `author` | 作者名，可重复出现。 |
| `filename` | 输出 EPUB 路径，默认为 `result.epub`。相对路径以 `.i2e` 所在目录为基准；绝对路径直接使用。 |
| `cover` | 封面图片路径。相对路径以 `.i2e` 所在目录为基准；绝对路径直接使用。省略时使用第一张图片。 |

### 章节与图片

- `|章节标题` 开始一个新章节。
- 章节标记之后的非空行均为图片路径。相对路径以 `.i2e` 所在目录为基准；绝对路径直接使用。
- 第一个章节标记之前的图片会被放入一个无标题章节。

```ini
|第一章
images/001.jpg
images/002.jpg

|第二章
images/003.jpg
```

> **注意**：`t` 生成的模板包含 `>cover will use first image if cover not specified` 占位行。它不是注释：运行 `g` 前请删除或清空该行，否则这整句话会被当作封面路径，导致生成失败。

## 构建独立可执行文件

完整的 Nuitka 编译命令保存在 `nuitka_command.txt` 中：

```bash
python3 -m nuitka --standalone --follow-imports --include-package=ebooklib --output-filename=img2epub img2epub.py
```

构建产物会写入 `img2epub.build/` 和 `img2epub.dist/`。

## 注意事项与限制

- 图片以文件名（不含目录）嵌入，因此整本书中的图片文件名必须唯一。
- 图片 MIME 类型直接根据扩展名生成，例如 `.jpg` 会被声明为 `image/jpg`。

## 许可证

本项目基于 GNU Affero General Public License v3.0 发布。详见 [LICENSE](LICENSE)。
