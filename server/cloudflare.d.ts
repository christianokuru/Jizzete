interface WorkerEnv {
  HYPERDRIVE: { connectionString: string }
  ORDER_LIMITER?: { limit: (options: { key: string }) => Promise<{ success: boolean }> }
}

declare module 'h3' {
  interface H3EventContext {
    cloudflare: { env: WorkerEnv }
  }
}

export {}
