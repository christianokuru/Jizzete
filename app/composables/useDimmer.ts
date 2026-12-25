/** Light level from 0 to 100. `glide` moves it with a CSS transition, so the compositor does the work. */
export function useDimmer(initial = 0) {
  const level = ref(initial)
  const glideMs = ref(0)
  let touched = false

  function glide(to: number, duration: number) {
    glideMs.value = duration
    level.value = to
  }

  /** What the customer's hand does: immediate, and it cancels the automatic warm-up for good. */
  const manual = computed({
    get: () => level.value,
    set(value: number) {
      touched = true
      glide(value, 0)
    },
  })

  function toggle() {
    touched = true
    glide(level.value > 50 ? 0 : 100, 700)
  }

  function warmUp(duration: number) {
    if (touched) return
    touched = true
    glide(100, duration)
  }

  return { level, manual, glideMs, toggle, warmUp }
}
