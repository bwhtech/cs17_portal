# Web projects

A student can build a small site in the portal and see it as a page. Projects > New project >
Web project opens an editor with the code on one side and the page on the other.

## For students

- A new project starts with an empty `index.html` and `style.css`.
- The **+** button adds a new file, uploads files, or uploads a whole folder with its
  sub folders.
- The page follows the code as it is typed. The work saves by itself.
- Links between the pages of the project work. A link to another website opens in a new tab.
- **Full screen** shows the page alone on the whole screen, in the editor and in the Gallery. Esc
  goes back. Browsers that cannot do this, such as Safari on an iPhone, do not show the button.
- Music can play from a link that starts with `https://`. With `autoplay` it starts by itself in the
  Gallery. In the editor it waits for the play button.
- A note under the page names a file the page asks for that is not in the project.
- **Share with class** on the project card puts it in the Gallery. Classmates see the page and
  its code, and can make their own copy.
- Faculty can share a project the same way, to give students a page to start from. Faculty with
  no cohort share with every class.

## Limits

| What | Limit |
|---|---|
| File types | HTML, CSS, SVG, PNG, JPG, JPEG, GIF, WEBP |
| An image | 2 MB |
| Any other file | 512 KB |
| A whole project | 5 MB and 100 files |

JavaScript does not run, and embedded pages such as a YouTube video are not shown.

## Zip submissions

The same page view opens for an HTML file in a zip submission. See
[zip-preview.md](zip-preview.md).

## How it works

The files are kept as one private zip in `site_file` on `CS17 Project`. `cs17_portal/web_project.py`
reads it and writes only the files that changed.

`dashboard/src/lib/webPage.ts` puts the stylesheets and images inside the page, and
`components/web/WebPreview.vue` shows it in a sandboxed iframe with no access to the portal. Its
content security policy blocks every script but the small one that handles links and scrolling.
