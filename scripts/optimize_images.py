"""
Simple image optimizer for the project images.
- Resizes images to a max width (default 1200px)
- Re-saves JPEGs with quality=80 (you can lower to 70 for more size reduction)
- Optionally converts to WebP (recommended if you can serve it)

Usage (from project root):
    python scripts/optimize_images.py --path app/static/images --max-width 1200 --quality 80 --convert-webp

This script overwrites files in-place but creates a backup (.bak) before changing.
"""
import argparse
import os
from PIL import Image


def optimize_image(path, max_width=1200, quality=80, convert_webp=False):
    try:
        im = Image.open(path)
    except Exception as e:
        print(f"skip {path}: {e}")
        return

    # create a small backup
    bak = path + '.bak'
    if not os.path.exists(bak):
        try:
            os.rename(path, bak)
            src = bak
        except Exception:
            src = path
    else:
        src = path

    try:
        im = Image.open(src)
        w,h = im.size
        if w > max_width:
            new_h = int(max_width * h / w)
            im = im.resize((max_width, new_h), Image.LANCZOS)

        # determine extension
        base,ext = os.path.splitext(path)
        ext_low = ext.lower()

        if convert_webp:
            out_path = base + '.webp'
            im.save(out_path, 'WEBP', quality=quality, method=6)
            print(f"converted {path} -> {out_path}")
            # optionally remove .bak
            try:
                os.remove(bak)
            except Exception:
                pass
        else:
            if ext_low in ('.jpg', '.jpeg'):
                im.save(path, 'JPEG', quality=quality, optimize=True)
            elif ext_low == '.png':
                # for PNG, Pillow can't reduce as much; save with optimize
                im.save(path, 'PNG', optimize=True)
            else:
                # for other types, overwrite with JPEG
                out_path = base + '.jpg'
                im = im.convert('RGB')
                im.save(out_path, 'JPEG', quality=quality)
                print(f"converted {path} -> {out_path}")
                try:
                    os.remove(bak)
                except Exception:
                    pass
                return
            print(f"optimized {path}")
            try:
                os.remove(bak)
            except Exception:
                pass
    except Exception as e:
        print(f"error processing {path}: {e}")
        # restore backup if something went wrong
        if os.path.exists(bak) and not os.path.exists(path):
            os.rename(bak, path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--path', default='app/static/images', help='Images directory')
    parser.add_argument('--max-width', type=int, default=1200)
    parser.add_argument('--quality', type=int, default=80)
    parser.add_argument('--convert-webp', action='store_true')
    args = parser.parse_args()

    root = args.path
    if not os.path.isdir(root):
        print('path not found:', root)
        raise SystemExit(1)

    for dirpath,dirs,files in os.walk(root):
        for f in files:
            if f.lower().endswith(('.jpg','.jpeg','.png')):
                p = os.path.join(dirpath,f)
                optimize_image(p, max_width=args.max_width, quality=args.quality, convert_webp=args.convert_webp)

    print('done')
