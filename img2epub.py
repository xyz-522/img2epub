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
    p = os.path.join(path, '.i2e')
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
    config_path = os.path.join(path, '.i2e')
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
        with open(os.path.join(path, meta[METAKEY_COVER][0]), 'rb') as cover_img:
            book.set_cover('cover_' + os.path.basename(meta[METAKEY_COVER][0]), cover_img.read())
            cover_specified = True

    # add images 
    image_id_number = 0
    for img in images:
        with open(os.path.join(path, img), 'rb') as img_f:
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
            toc.append(epub.Link('chapter' + str(chapter_index) + '.htmlx', ch.title, 'chapter' + str(chapter_index) + 'link'))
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
    epub.write_epub(os.path.join(path, meta[METAKEY_FILENAME][0]), book)

    print('epub generated: ', os.path.join(path, meta[METAKEY_FILENAME][0]))

###### CLI

def cli_help(): 
    print('useage: ')
    print('  h: help')
    print('  t [path]: create template config at path')
    print('  g [path]: generate epub by config')

def cli_template(path:[str]): 
    err_count = 0
    for p in path: 
        try:
            generate_template_at(p)
        except: 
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
        except: 
            print('error when generate epub at: ', p)
            traceback.print_exc()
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
