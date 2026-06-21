#!/usr/bin/env python3
import os

# 文件顺序
files = [
    "1.txt",
    "1.1.txt",
    "2.txt",
    "2.1.txt",
    "3.txt",
    "3.1.txt",
    "4.txt",
    "4.1.txt"
]

def extract_body(lines):
    """从LaTeX文档行中提取\begin{document}和\end{document}之间的内容，如果不存在则返回所有行"""
    in_body = False
    body = []
    has_document = False
    for line in lines:
        if line.strip() == r"\begin{document}":
            in_body = True
            has_document = True
            continue
        if line.strip() == r"\end{document}":
            break
        if in_body:
            body.append(line)
    if not has_document:
        # 没有文档环境，返回所有行
        return lines
    return body

def extract_preamble(lines):
    """提取文档类定义到\begin{document}之前的部分作为导言"""
    preamble = []
    for line in lines:
        if line.strip() == r"\begin{document}":
            break
        preamble.append(line)
    return preamble

def main():
    # 首先从第一个文件提取导言（假设它有文档类）
    with open(files[0], 'r', encoding='utf-8') as f:
        lines = f.readlines()
    preamble = extract_preamble(lines)
    
    bodies = []
    for fname in files:
        with open(fname, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        body = extract_body(lines)
        bodies.append(body)
    
    # 写入合并后的文件
    with open("merged.tex", 'w', encoding='utf-8') as out:
        out.writelines(preamble)
        out.write(r"\begin{document}" + "\n")
        for body in bodies:
            out.writelines(body)
        out.write(r"\end{document}" + "\n")
    
    print("合并完成，输出文件 merged.tex")

if __name__ == "__main__":
    main()