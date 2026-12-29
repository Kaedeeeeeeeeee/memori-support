# memori 官网

- 改文案：编辑 `_src/copy_ja.py`、`copy_en.py`、`copy_zh.py`，然后运行 `python3 _src/build.py`，把生成的 HTML 一起提交。不要直接改生成的页面。
- 根目录 `index.html` 和 `/ja/` 内容相同，canonical 指向 `/ja/`。它是 App Store 登记的支持网址，必须保留支持入口和邮箱。
- `privacy.html` 是 App Store 登记的隐私政策网址，手工维护，构建脚本不碰它。日语、英语版在 `copy_ja.py`、`copy_en.py` 的 `p` 里；三个版本要一起改，日期也要一致。
- 写指南：把 `_src/ja/guide/_template.html` 复制成 `_src/ja/guide/<slug>.html` 再构建。有文章时才会生成 `/ja/guide/`、导航链接和 sitemap 条目；网址是 `/ja/guide/<slug>/`；第一行的 `ct` 必填，不能和别的文章重复；正文里引用图片写 `{up}assets/...`。
- 价格、功能改动后同步改三种语言的文案和 `build.py` 里的 `UPDATED`。
- 以下划线开头的目录不会被 GitHub Pages 发布，所以仓库里不能加 `.nojekyll`。
- App 仓库的 `tools/prepare_support.py` 仍会生成旧版 `index.html` 和 `privacy.html`，不要把它的输出覆盖到这里。
