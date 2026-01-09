<script lang="ts">
  import { Button } from "$lib/components/ui/button"
  import { Input } from "$lib/components/ui/input"

  interface UrlItem {
    short_code: string
    original_url: string
  }

  let url = $state('')
  let shortUrl = $state('')
  let error = $state('')
  let loading = $state(false)
  let recentUrls = $state<UrlItem[]>([])

  async function shorten() {
    if (!url) return

    loading = true
    error = ''
    shortUrl = ''

    try {
      const res = await fetch('/shorten', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url })
      })

      if (!res.ok) {
        const data = await res.json()
        throw new Error(data.detail || 'Failed to shorten URL')
      }

      const data = await res.json()
      shortUrl = `${window.location.origin}/${data.short_code}`
      url = ''
      loadRecent()
    } catch (e) {
      error = (e as Error).message
    } finally {
      loading = false
    }
  }

  async function loadRecent() {
    try {
      const res = await fetch('/api/urls')
      if (res.ok) {
        recentUrls = await res.json()
      }
    } catch {}
  }

  function copyToClipboard() {
    navigator.clipboard.writeText(shortUrl)
  }

  $effect(() => {
    loadRecent()
  })
</script>

<div class="dark min-h-screen bg-background text-foreground">
  <div class="max-w-2xl mx-auto px-4 py-16">
    <h1 class="text-4xl font-bold text-center mb-8">URL Shortener</h1>

    <form onsubmit={(e) => { e.preventDefault(); shorten() }} class="flex gap-2 mb-6">
      <Input
        type="text"
        bind:value={url}
        placeholder="example.com or https://example.com"
        class="flex-1"
      />
      <Button type="submit" disabled={loading}>
        {loading ? '...' : 'Shorten'}
      </Button>
    </form>

    {#if error}
      <div class="p-4 mb-6 bg-destructive/20 border border-destructive rounded-lg text-destructive">
        {error}
      </div>
    {/if}

    {#if shortUrl}
      <div class="p-4 mb-6 bg-green-900/30 border border-green-700 rounded-lg">
        <div class="flex items-center gap-2">
          <a href={shortUrl} target="_blank" class="text-green-400 hover:underline flex-1 truncate">
            {shortUrl}
          </a>
          <Button variant="secondary" size="sm" onclick={copyToClipboard}>
            Copy
          </Button>
        </div>
      </div>
    {/if}

    {#if recentUrls.length > 0}
      <div class="mt-12">
        <h2 class="text-xl font-semibold mb-4 text-muted-foreground">Recent URLs</h2>
        <div class="space-y-2">
          {#each recentUrls as item}
            <div class="p-3 bg-card border border-border rounded-lg flex items-center gap-4">
              <code class="text-primary font-mono">{item.short_code}</code>
              <span class="text-muted-foreground">→</span>
              <a href={item.original_url} target="_blank" class="text-muted-foreground hover:text-foreground truncate flex-1">
                {item.original_url}
              </a>
            </div>
          {/each}
        </div>
      </div>
    {/if}
  </div>
</div>
