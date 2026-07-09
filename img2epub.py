import sys
import os 
import json 
from ebooklib import epub

###### TEMPLATE GEN

METAKEY_IDENTIFIER = 'identifier'
METAKEY_TITLE = 'title'
METAKEY_LANGUAGE = 'language'
METAKEY_AUTHOR = 'author'
METAKEY_FILENAME = 'filename'

def generate_template_at(path:str):
    with open(os.path.join(path, '.i2e'), 'w') as f:
        f.write('>' + METAKEY_IDENTIFIER + ' \n')
        f.write('>' + METAKEY_TITLE + ' \n')
        f.write('>' + METAKEY_LANGUAGE + ' \n')
        f.write('>' + METAKEY_AUTHOR + ' \n')
        f.write('>' + METAKEY_FILENAME + 'result.epub \n')
        f.write('\n')
        f.write('#ch1 title \n')
        f.write('img/1/path/ \n')
        f.write('img/2/path/ \n')
        f.write('img/3/path/ \n')



###### CLI

def cli_help(): 
    print('useage: ')
    print('  h: help')
    print('  t [path]: create template config at path')
    print('  g [path]: generate epub by config')

def cli_template(path:[str]): 
    for p in path: 
        generate_template_at(p)

def cli_generate(path:[str]): 
    pass

argv = sys.argv
if argv[1] in ('h', 'H', 'help', 'Help'):
    cli_help()
elif argv[1] in ('t', 'T', 'template', 'Template'):
    cli_template(argv[2:])
elif argv[1] in ('g', 'G', 'generate', 'Generate'):
    cli_generate(argv[2:])
else: 
    print('unknown mode: ', argv[1])
    cli_help()
