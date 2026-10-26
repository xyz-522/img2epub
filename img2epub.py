import sys
import os 
import traceback
from ebooklib import epub

###### CONSTANTS 

METAKEY_IDENTIFIER = 'identifier'
METAKEY_TITLE = 'title'
METAKEY_LANGUAGE = 'language'
METAKEY_AUTHOR = 'author'
METAKEY_FILENAME = 'filename'
METAKEY_COVER = 'cover'

META_START = '>'
CH_START = '|'

###### TEMPLATE GEN

def generate_template_at(path:str):
    p = os.path.abspath(path)
    if os.path.isdir(p):
        p = os.path.join(p, '.i2e')

    parent = os.path.dirname(p)
    if not os.path.isdir(parent):
        print('warning: parent directory does not exist, skipping template: ', p)
        return
    if os.path.exists(p):
        print('warning: template already exists, skipping: ', p)
        return

    with open(p, 'w', encoding='utf-8') as f:
        f.write(META_START + METAKEY_IDENTIFIER + ' \n')
        f.write(META_START + METAKEY_TITLE + ' \n')
        f.write(META_START + METAKEY_LANGUAGE + ' \n')
        f.write(META_START + METAKEY_AUTHOR + ' \n')
        f.write(META_START + METAKEY_FILENAME + ' result.epub \n')
        f.write(META_START + METAKEY_COVER + ' will use first image if cover not specified\n')
        f.write('\n')
        f.write(CH_START + 'ch1 title \n')
        f.write('img/1/path/ \n')
        f.write('img/2/path/ \n')
        f.write('img/3/path/ \n')

    print('add template at: ', p)

###### GEN EPUB 

class Chapter:
    def __init__(self, title=None, imgs=[]):
        self.title = title
        self.imgs = imgs

def generate_epub_for(path:str):
    config_path = os.path.abspath(path)
    if os.path.isdir(config_path):
        config_path = os.path.join(config_path, '.i2e')
    config_dir = os.path.dirname(config_path)
    meta = {
        METAKEY_IDENTIFIER : [],
        METAKEY_TITLE : [],
        METAKEY_LANGUAGE : [],
        METAKEY_AUTHOR : [], 
        METAKEY_FILENAME : [], 
        METAKEY_COVER : []
    }
    chapter = [Chapter(None, [])]
    images = []
    
    # parse config
    with open(config_path, 'r', encoding='utf-8') as f:
        conf_lines = f.readlines()
        for line in conf_lines:
            if ''.join(line.split()) == '':
                continue
            elif line.strip().startswith(META_START):
                tokens = line.strip()[1:].split(' ', 1)
                if tokens[0] not in meta:
                    meta[tokens[0]] = []
                if len(tokens) > 1:
                    meta[tokens[0]].append(tokens[1].strip())
            elif line.strip().startswith(CH_START):
                chapter.append(Chapter(line.strip()[1:], []))
            else:
                chapter[-1].imgs.append(line.strip())
                images.append(line.strip())

    if not chapter[0].imgs:
        chapter.pop(0)

    if not meta[METAKEY_FILENAME]:
        meta[METAKEY_FILENAME].append('result.epub')

    # create book
    book = epub.EpubBook()

    # set meta
    if METAKEY_IDENTIFIER in meta and meta[METAKEY_IDENTIFIER]:
        book.set_identifier(meta[METAKEY_IDENTIFIER][0])
    if METAKEY_TITLE in meta and meta[METAKEY_TITLE]:
        book.set_title(meta[METAKEY_TITLE][0])
    if METAKEY_LANGUAGE in meta and meta[METAKEY_LANGUAGE]:
        book.set_language(meta[METAKEY_LANGUAGE][0])
    if METAKEY_AUTHOR in meta and meta[METAKEY_AUTHOR]:
        for a in meta[METAKEY_AUTHOR]:
            book.add_author(a)

    # add cover if specified
    cover_specified = False
    if METAKEY_COVER in meta and meta[METAKEY_COVER]:
        cover_path = meta[METAKEY_COVER][0]
        if not os.path.isabs(cover_path):
            cover_path = os.path.join(config_dir, cover_path)
        with open(cover_path, 'rb') as cover_img:
            book.set_cover('cover_' + os.path.basename(meta[METAKEY_COVER][0]), cover_img.read())
            cover_specified = True

    # add images 
    image_id_number = 0
    for img in images:
        image_path = img
        if not os.path.isabs(image_path):
            image_path = os.path.join(config_dir, image_path)
        with open(image_path, 'rb') as img_f:
            img_f_content = img_f.read()

            # use first image as cover if not specified
            if not cover_specified and image_id_number == 0:
                book.set_cover('cover_' + os.path.basename(img), img_f_content)

            # add image as content 
            book.add_item(epub.EpubImage(                
                    uid = "img" + str(image_id_number), 
                    file_name = os.path.basename(img), 
                    media_type = "image/" + os.path.splitext(img)[-1].replace(".", ""), 
                    content = img_f_content))
        image_id_number += 1

    # add xhtml
    htmlx_style_tag = '<link href="global-style.css" rel="stylesheet">\n'
    htmlxs = []
    chapter_index = 0
    for ch in chapter:
        htmlx_content = htmlx_style_tag[:]
        for img in ch.imgs:
            htmlx_content += '<img alt=' + '"' + os.path.basename(img) + '" ' + 'src=' + '"' + os.path.basename(img) + '"/>\n'
        current_htmlx = epub.EpubHtml(
            file_name = 'chapter' + str(chapter_index) + '.xhtml', 
            uid = 'chapter' + str(chapter_index))
        current_htmlx.content = htmlx_content
        book.add_item(current_htmlx)
        htmlxs.append(current_htmlx)
        chapter_index += 1

    # add toc 
    chapter_index = 0
    toc = []
    for ch in chapter:
        if ch.title:
            toc.append(epub.Link('chapter' + str(chapter_index) + '.xhtml', ch.title, 'chapter' + str(chapter_index) + 'link'))
        chapter_index += 1
    book.toc = toc

    # add spine 
    book.spine = htmlxs

    # add style 
    book.add_item(epub.EpubItem(
        uid = "global-style", 
        file_name = "global-style.css", 
        media_type = "text/css", 
        content = '''
                html, body {
                    height: 100%;
                }

                img {
                    height: 100%;
                    object-fit: contain;
                }
                '''))

    # add ncx and nav
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    # write epub
    output_path = meta[METAKEY_FILENAME][0]
    if not os.path.isabs(output_path):
        output_path = os.path.join(config_dir, output_path)
    epub.write_epub(output_path, book)

    print('epub generated: ', output_path)

###### CLI

def cli_help(): 
    print('usage:')
    print('  h: show this help')
    print('  t [path ...]: create template(s); directory paths use .i2e, file paths use that filename')
    print('  g [path ...]: generate EPUB(s); directory paths use .i2e, file paths use that config')
    print('  with no path, both t and g use the current directory.')
    print('  t skips existing templates and paths whose parent directory does not exist.')
    print('  g skips missing or invalid config files with a warning.')
    print('  image, cover, and output paths in a config may be absolute or relative to that config file.')

def cli_template(path:[str]): 
    err_count = 0
    generated_paths = set()
    for p in path: 
        try:
            target = os.path.abspath(p)
            if os.path.isdir(target):
                target = os.path.join(target, '.i2e')
            normalized_target = os.path.normcase(os.path.normpath(target))
            if normalized_target in generated_paths:
                continue
            generated_paths.add(normalized_target)
            generate_template_at(target)
        except Exception:
            print('error when generate template at: ', p)
            traceback.print_exc()
            err_count += 1

    print('done') 
    if err_count > 0:
        print('error count: ', err_count)

def cli_generate(path:[str]): 
    err_count = 0
    for p in path: 
        try:
            generate_epub_for(p)
        except Exception as e:
            print('warning: error when generate epub at: ', p, e)
            err_count += 1

    print('done') 
    if err_count > 0:
        print('error count: ', err_count)

argv = sys.argv
if len(argv)  < 2:
    cli_help()
elif argv[1] in ('h', 'H', 'help', 'Help'):
    cli_help()
elif argv[1] in ('t', 'T', 'template', 'Template'):
    cli_template(argv[2:] if argv[2:] else ['./'])
elif argv[1] in ('g', 'G', 'generate', 'Generate'):
    cli_generate(argv[2:] if argv[2:] else ['./'])
else: 
    print('unknown mode: ', argv[1])
    cli_help()
