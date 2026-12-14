# 构建与验证

需要 macOS、Python 3、Xcode 命令行工具，以及 Apple 的 [Dictionary Development Kit](https://developer.apple.com/download/all/?q=Additional%20Tools%20for%20Xcode)（DDK）。仓库不含 Apple 编译工具。

先将 `DDK` 设为解压后的工具包目录，确保其中有 `bin/build_dict.sh`，再从仓库根目录运行以下命令。

```sh
export DDK="/path/to/Dictionary Development Kit"
python3 source/build.py "$DDK"
```

首行输出临时构建目录，最后一行输出词典包路径。若要离线解析 plist 的 DTD，可将本地 XML catalog 的路径作为第二个参数传入。发布版使用 Apple DDK 12.5 和 [macos-dictionary-builder 的 catalog](https://github.com/relikd/macos-dictionary-builder/tree/78d49af6a337604365eaf2623293b7ca64dcce96/src/resources)。

将下方的 `BUILD` 替换为首行输出的目录。验证脚本用本机 Dictionary Services 从词典包读取译名和正文，并检查交叉引用，无需先安装。

```sh
export BUILD="/path/to/build"
python3 source/verify.py "$BUILD" "$BUILD/objects/英汉人工智能词典.dictionary"
python3 source/package.py "$BUILD/objects/英汉人工智能词典.dictionary"
```

## 编辑词条

`source/` 下各主题的文本文件每行六栏，依次为英文、中文、领域、释义、别名、例子或提示。用 `|` 分栏，多个别名用 `;` 分隔。最后两栏可以留空。相关词组写在 `related.txt`，每行一组。扩展词表的来源见[署名说明](NOTICE.md)。

```text
embedding|嵌入向量|自然语言处理|用向量表示词或其他对象。|embeddings;嵌入|word embedding → 词嵌入
```

若从旧版升级，请从 `~/Library/Dictionaries/` 移出旧包（早期版本名为 `AI Research.dictionary`），再放入新版并重启「词典」。若查词浮窗仍显示旧版，可退出并重新打开正在阅读的应用。
