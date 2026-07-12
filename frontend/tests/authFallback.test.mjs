import test from 'node:test'
import assert from 'node:assert/strict'
import { getDemoAuthPayload, getFallbackChatReply } from '../src/utils/authFallback.mjs'

test('builds a usable demo auth payload', () => {
  const payload = getDemoAuthPayload()
  assert.equal(payload.access_token, 'demo-access-token')
  assert.equal(payload.farmer.name, 'Demo Farmer')
})

test('returns a helpful fallback chat reply', () => {
  const reply = getFallbackChatReply('My rice leaves are turning yellow')
  assert.match(reply.toLowerCase(), /yellow|disease|rice/)
})
