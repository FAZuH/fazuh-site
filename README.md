# fazuh-site

[FAZuH’s portfolio](https://fazuh.com) is a static site. Serve the contents of
`public/` at the web root. The site needs no build step or external services.

## Preview

Run `./dev.sh` with Python 3 installed. Open http://localhost:8080 and refresh
after edits. To use another port, run `./dev.sh dev 8081`.

For the container preview, run `docker compose up --build` instead.

## Update the site

- Edit the text and links in `public/index.html`. Add featured projects under
  `#projects` and the rest under `#directory`. `public/site.js` adds featured
  projects to the index automatically.
- When you change the featured projects, regenerate their art from
  `art-src/projects/`. Update the scene interactions in `public/projects.js`.
  Keep the project buttons, images, and `previews` entries in the same order.
- Update the homelab totals and date together. Count each configured node and
  one stack per tracked Compose file under that node. Count the services in
  those files, not the running containers.
- Edit `public/site.css` for the shared layout and `public/site.js` for navigation
  and scroll progress. `public/audio.js` plays music and sound effects after the
  visitor enables music.
- Edit each scene in its own CSS and JavaScript files, such as `public/lab.css`
  and `public/lab.js` for the homelab. Use `animate(element, render)` from
  `public/motion.js` to respect the Motion button and reduced motion preferences.
  In `render(time, dt, moving)`, draw a still frame when `moving` is false.

Run `./dev.sh lint` with Node.js, Bash, and Git installed.

### Regenerate scene art

The site serves the images in `public/art/` directly. To regenerate them, use
Python 3.10 or later and Pillow with WebP support.

Edit the source in `art-src/`. From the repository root, run the commands for
the affected scenes. Each command overwrites images under `public/art/`.

After you rebuild the hero, run `preview.py`. It uses `public/art/hero/sunset.webp`
to create the 1200 × 630 link preview at `public/art/preview.png`.

```sh
python3 -B art-src/hero/build.py
python3 -B art-src/hero/preview.py
python3 -B art-src/projects/hyprstroke.py
python3 -B art-src/projects/lab-ops.py
python3 -B art-src/projects/papercuts.py
python3 -B art-src/lab/room.py
python3 -B art-src/agents/workshop.py
python3 -B art-src/about/desk.py
python3 -B art-src/about/kitten.py
python3 -B art-src/footer/build.py
```

## License

[MIT](LICENSE). The local font subsets use the SIL Open Font License.
See [DM Sans](public/fonts/dm-sans-LICENSE.txt) and [JetBrains Mono](public/fonts/jetbrains-mono-LICENSE.txt).
