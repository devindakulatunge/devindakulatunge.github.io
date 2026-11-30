import { defineConfig } from 'astro/config';

export default defineConfig({
  site: process.env.SITE_URL || 'https://devinda.io',
  output: 'static',
  trailingSlash: 'always',
  redirects: {
    '/work/pico-tone/': '/work/pip/',
  },
  devToolbar: { enabled: false },
});
