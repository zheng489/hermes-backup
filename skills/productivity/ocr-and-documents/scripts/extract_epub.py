#!/usr/bin/env python3
"""
Extract text from EPUB e-books.

Usage:
  python extract_epub.py path/to/book.epub [--output out.txt] [--verbose]

On Windows (git-bash / MSYS2):
  - Use Windows-style paths: C:/Users/name/Desktop/book.epub
  - Do NOT use /c/Users/... MSYS2 paths
  - /tmp/ maps to AppData\\Local\\Temp\\ but Windows Python cannot read MSYS2 /tmp/
    so use os.path.expanduser("~") + "\\AppData\\Local\\Temp\\..." instead

Outputs:
  - Chapter-by-chapter text with headings
  - Table of contents at the start
"""

import html, re, os, sys, zipfile, json
from pathlib import Path

def extract_epub(epub_path, verbose=False):
    """Extract text from EPUB. Returns list of chapter dicts and full text."""
    with zipfile.ZipFile(epub_path, 'r') as z:
        # Find OPF
        opf_path = None
        container = z.read("META-INF/container.xml").decode("utf-8")
        opf_match = re.search(r'full-path="([^"]+\.opf)"', container)
        if opf_match:
            opf_path = opf_match.group(1)
        else:
            # Fallback: find first .opf
            for f in z.namelist():
                if f.endswith('.opf'):
                    opf_path = f
                    break
        
        if not opf_path:
            raise ValueError("No OPF file found in EPUB")
        
        opf_dir = os.path.dirname(opf_path)
        opf_content = z.read(opf_path).decode("utf-8")
        
        # Read TOC
        toc_entries = []
        try:
            ncx_path = opf_path.replace('.opf', '.ncx')
            # Search for ncx
            for f in z.namelist():
                if f.endswith('.ncx'):
                    ncx_content = z.read(f).decode("utf-8")
                    navs = re.findall(r'<navLabel><text>(.*?)</text></navLabel>', ncx_content, re.DOTALL)
                    toc_entries = [html.unescape(t) for t in navs]
                    break
        except:
            pass
        
        # Get spine order from OPF
        spine = re.findall(r'<itemref idref="([^"]+)"', opf_content)
        id2href = {}
        for m in re.finditer(r'<item id="([^"]+)"[^>]*href="([^"]+)"', opf_content):
            id2href[m.group(1)] = m.group(2)
        
        # Collect text files in order
        html_files = []
        for item_id in spine:
            href = id2href.get(item_id, "")
            if href and (href.endswith('.html') or href.endswith('.xhtml') or href.endswith('.htm')):
                full_path = os.path.join(opf_dir, href)
                # Normalize path separators
                full_path = full_path.replace('\\', '/')
                html_files.append(full_path)
        
        # If spine parsing yields nothing, fall back to sorted text files
        if not html_files:
            for f in sorted(z.namelist()):
                if f.endswith('.html') or f.endswith('.xhtml') or f.endswith('.htm'):
                    html_files.append(f)
        
        # Extract text from each file
        chapters = []
        for hf in html_files:
            try:
                content = z.read(hf).decode("utf-8")
            except:
                try:
                    content = z.read(hf).decode("gbk")
                except:
                    if verbose:
                        print(f"  Skipping {hf}: cannot decode", file=sys.stderr)
                    continue
            
            # Get heading
            hm = re.search(r'<h[1-6][^>]*>(.*?)</h[1-6]>', content, re.DOTALL)
            heading = ""
            if hm:
                heading = html.unescape(re.sub(r'<[^>]+>', '', hm.group(1))).strip()
            
            # Strip scripts/styles
            content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL)
            content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.DOTALL)
            
            # Extract paragraphs
            parts = []
            for tag in ['p', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'td', 'th', 'blockquote']:
                for m in re.finditer(rf'<{tag}[^>]*>(.*?)</{tag}>', content, re.DOTALL):
                    t = html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()
                    t = re.sub(r'\s+', ' ', t).strip()
                    if t and len(t) > 1:
                        parts.append(t)
            
            # Fallback: body text
            if not parts:
                bm = re.search(r'<body[^>]*>(.*?)</body>', content, re.DOTALL)
                if bm:
                    bt = html.unescape(re.sub(r'<[^>]+>', '', bm.group(1))).strip()
                    parts = [l.strip() for l in bt.split('\n') if l.strip()]
            
            if parts or heading:
                chapters.append({
                    "heading": heading,
                    "file": hf,
                    "text": parts
                })
    
    return chapters, toc_entries


def format_output(chapters, toc_entries, verbose=False):
    """Format chapters as readable text."""
    lines = []
    
    if toc_entries:
        lines.append("=== 目录 ===")
        for i, t in enumerate(toc_entries):
            lines.append(f"  {i+1}. {t}")
        lines.append("")
    
    lines.append("=" * 60)
    lines.append("")
    
    for ch in chapters:
        if ch["heading"]:
            lines.append("")
            lines.append("=" * 50)
            lines.append(f"  {ch['heading']}")
            lines.append("=" * 50)
            lines.append("")
        for p in ch["text"]:
            lines.append(p)
            lines.append("")
    
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python extract_epub.py <epub_path> [--output out.txt] [--verbose]", file=sys.stderr)
        sys.exit(1)
    
    epub_path = sys.argv[1]
    output_path = None
    verbose = False
    
    for i, arg in enumerate(sys.argv[2:], 2):
        if arg == "--output" and i + 1 < len(sys.argv):
            output_path = sys.argv[i + 1]
        elif arg == "--verbose":
            verbose = True
    
    if not os.path.exists(epub_path):
        print(f"Error: File not found: {epub_path}", file=sys.stderr)
        sys.exit(1)
    
    if verbose:
        print(f"Processing: {epub_path}", file=sys.stderr)
    
    chapters, toc = extract_epub(epub_path, verbose=verbose)
    
    if verbose:
        print(f"Chapters: {len(chapters)}", file=sys.stderr)
        print(f"TOC entries: {len(toc)}", file=sys.stderr)
    
    output = format_output(chapters, toc, verbose=verbose)
    
    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(output)
        if verbose:
            print(f"Written to: {output_path}", file=sys.stderr)
    else:
        print(output)
