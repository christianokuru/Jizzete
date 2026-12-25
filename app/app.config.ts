const field = 'block w-full appearance-none rounded-control border-0 bg-ember px-4 text-base text-bone inset-ring inset-ring-seam placeholder:text-ash hover:inset-ring-ash aria-invalid:inset-ring-alarm'

/** Nuxt UI runs unstyled here (see nuxt.config.ts), so these classes are the whole look. */
export default defineAppConfig({
  ui: {
    icons: { close: 'i-jz-close', loading: 'i-jz-loading' },
    button: {
      slots: {
        base: 'inline-flex min-h-12 items-center justify-center gap-2.5 rounded-control px-6 py-3 text-center text-base/tight font-medium transition-colors',
        leadingIcon: 'size-5 shrink-0',
        trailingIcon: 'size-5 shrink-0',
      },
      variants: {
        variant: {
          solid: 'bg-bone text-night hover:bg-lit disabled:bg-seam disabled:text-ash',
          outline: 'text-bone inset-ring inset-ring-ash hover:bg-ember hover:inset-ring-bone',
          ghost: 'text-bone hover:bg-seam',
        },
        block: { true: 'w-full' },
        square: { true: 'size-11 min-h-11 p-0' },
        loading: { true: { leadingIcon: 'animate-spin' } },
      },
    },
    input: { slots: { root: 'relative block w-full', base: `${field} h-13` } },
    textarea: { slots: { root: 'relative block w-full', base: `${field} resize-none py-3` } },
    formField: {
      slots: {
        labelWrapper: 'flex items-baseline justify-between gap-3',
        label: 'text-sm font-medium text-bone',
        container: 'mt-1.5',
        hint: 'text-sm text-ash',
        help: 'mt-1.5 text-sm text-ash',
        error: 'mt-1.5 text-sm text-alarm',
      },
    },
    slideover: {
      slots: {
        overlay: 'fixed inset-0 bg-night/80 data-[state=closed]:animate-[fade-out_160ms_ease-in] data-[state=open]:animate-[fade-in_200ms_ease-out]',
        content: 'fixed inset-y-0 right-0 flex w-full flex-col bg-ember text-bone focus:outline-none sm:max-w-md data-[state=closed]:animate-[slide-out-to-right_160ms_ease-in] data-[state=open]:animate-[slide-in-from-right_240ms_ease-out]',
        header: 'flex h-header shrink-0 items-center justify-between pr-2 pl-5',
        title: 'font-display text-name',
        body: 'grow overflow-y-auto overscroll-contain px-5',
        footer: 'border-t border-seam px-5 pt-4 pb-[max(1.25rem,env(safe-area-inset-bottom))]',
      },
    },
  },
})
