# Tailwind CSS Setup Guide

## Installation Steps

✅ **Already Installed:** Tailwind CSS v4.1.18 via `@tailwindcss/cli`

1. **Build Tailwind CSS (one-time build):**
   ```bash
   npm run build-css
   ```

2. **For development (watch mode - automatically rebuilds on changes):**
   ```bash
   npm run watch-css
   ```

## Using Tailwind UI Components

Since you've purchased Tailwind CSS (Tailwind UI), you can now:

1. Copy component code from your Tailwind UI account
2. Paste it directly into your Django templates
3. The components will work with your compiled Tailwind CSS

## File Structure

- `static/src/input.css` - Your Tailwind CSS source file
- `static/css/output.css` - Compiled CSS (generated, don't edit directly)
- `tailwind.config.js` - Tailwind configuration (v4 compatible)
- `package.json` - Node.js dependencies and scripts

## Current Setup

- **Tailwind CSS Version:** v3.4.1
- **Status:** ✅ Configured and working
- **Note:** Using Tailwind CSS v3 for better compatibility with Django templates

## Notes

- The CDN version has been replaced with a proper build process
- Run `npm run build-css` after making changes to templates or before deploying
- Use `npm run watch-css` during development for automatic rebuilding
- Tailwind CSS v4 is fully compatible with your existing templates

