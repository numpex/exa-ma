import assert from 'node:assert/strict'
import { readFileSync, readdirSync, statSync } from 'node:fs'
import { dirname, join, relative } from 'node:path'
import { gunzipSync } from 'node:zlib'

const site = 'public'
const mount = new URL('https://numpex.github.io/exa-ma/')
const read = file => readFileSync(join(site, file), 'utf8')
const urls = new Set([...read('sitemap.xml').matchAll(/<loc>([^<]+)<\/loc>/g)].map(match => match[1]))
const { languages: { en } } = JSON.parse(read('pagefind/pagefind-entry.json'))
assert.equal(en.page_count, urls.size, 'The English index must cover the sitemap')
for (const asset of ['pagefind.js', 'pagefind-worker.js', `pagefind.${en.hash}.pf_meta`, `wasm.${en.wasm}.pagefind`]) {
  assert(statSync(join(site, 'pagefind', asset)).size, `Empty Pagefind asset: ${asset}`)
}

// Check the published fragments, including pages that use the custom catalog layout.
const fragments = join(site, 'pagefind/fragment')
let foundSection = false
for (const file of readdirSync(fragments).filter(name => name.endsWith('.pf_fragment'))) {
  const data = gunzipSync(readFileSync(join(fragments, file))).toString()
  const page = JSON.parse(data.slice('pagefind_dcd'.length))
  const path = page.url.replace(/^\//, '')
  assert(urls.delete(mount.href + path), `Unexpected or duplicate result: ${page.url}`)
  const html = read(path)
  assert.equal(html.match(/id="search-query"/g)?.length, 1, path)
  assert.match(html, /data-search="pagefind"/, path)
  assert.doesNotMatch(html, /Unresolved directive in|\/js\/vendor\/lunr\.js/, path)
  const root = html.match(/data-site-root-path="([^"]+)"/)?.[1]
  assert.equal(root, relative(dirname(path), '.') || '.', path)
  const entry = new URL(root + '/pagefind/pagefind-entry.json', new URL(path, mount))
  assert.equal(entry.href, mount.href + 'pagefind/pagefind-entry.json', path)
  if (path === 'software/concepts.html') {
    // A title-only search cannot find this text inside the Containers section.
    assert.match(page.content, /encapsulating the entire application stack/i)
    assert(page.anchors.some(anchor => anchor.id === '_containers'))
    assert(html.includes('id="_containers"'))
    foundSection = true
  }
}
assert(foundSection, 'Missing the software concepts section')
assert.deepEqual([...urls], [], 'Some published pages are missing from the index')
console.log(`Verified ${en.page_count} searchable pages under ${mount.pathname}`)
