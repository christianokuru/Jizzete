import type { H3Event } from 'h3'
import { drizzle } from 'drizzle-orm/node-postgres'
import { Client, Pool } from 'pg'
import * as schema from '../db/schema'

let localPool: Pool | undefined

/**
 * One client per request: a Worker cannot share sockets between requests, and Hyperdrive
 * keeps the real pool and closes our side when the request ends.
 * Pages must load data with useFetch, not a bare $fetch, which drops the event's bindings on the server.
 */
export async function useDb(event: H3Event) {
  if (import.meta.dev) {
    localPool ??= new Pool({ connectionString: process.env.DATABASE_URL })
    return drizzle(localPool, { schema })
  }
  const client = new Client({ connectionString: event.context.cloudflare.env.HYPERDRIVE.connectionString })
  await client.connect()
  return drizzle(client, { schema })
}

export type Database = Awaited<ReturnType<typeof useDb>>
