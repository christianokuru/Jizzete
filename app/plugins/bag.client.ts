export default defineNuxtPlugin((nuxtApp) => {
  const { bag, restore, save, storageKey } = useBag()

  // Async pages finish hydrating after the app mounts, so wait for them before showing saved state.
  nuxtApp.hooks.hookOnce('app:suspense:resolve', () => {
    restore()
    watch(bag, save, { deep: true })
    window.addEventListener('storage', ({ key }) => {
      if (key === storageKey) restore()
    })
  })
})
