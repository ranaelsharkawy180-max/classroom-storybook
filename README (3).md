# Good Communication vs. Bad Communication: A Classroom Storybook

A page-turning storybook in ten spreads. Each spread is an illustration on the left
page and the story on the right page. Swipe, drag, or tap the page edges to turn;
tap an illustration to open it full size. It works on a phone.

## What is in here

    index.html      the whole book: layout, the page-turn, the text
    pages.bin       the ten illustrations, packed
    narration.bin   the narration audio, packed (only present once clips are added)
    narration.js    which clip belongs to which spread
    build.py        repacks narration.bin from narration/*.mp3

The site is plain static files. It needs no build step and no server.

## Put it on GitHub Pages

1. Create a repository called `classroom-storybook`. Public, with no README and no
   .gitignore, so the folder below can be pushed straight into it.
2. From this folder:

       git init
       git add .
       git commit -m "Storybook"
       git branch -M main
       git remote add origin https://github.com/silentpearl382-wq/classroom-storybook.git
       git push -u origin main

3. In the repository: Settings, Pages, Source "Deploy from a branch", branch `main`,
   folder `/ (root)`, Save. The book appears at
   https://silentpearl382-wq.github.io/classroom-storybook/ within a minute or two.

Every path in the site is relative, so it works in a repository of any name, on any
account, and from a subfolder. It is a project page, not a user page, so it is served
under /classroom-storybook/ and not at the account root.

## Adding the narration

One clip per spread, named `01.mp3` through `10.mp3`, in a folder called `narration/`
next to `index.html`. Then:

    python3 build.py --audio-only

That rewrites `narration.bin` and `narration.js`, and the "Listen to this spread" and
"Play the whole book" buttons appear on the page. Nothing else needs to change.
