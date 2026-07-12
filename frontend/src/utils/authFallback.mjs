export function getDemoAuthPayload() {
  return {
    access_token: 'demo-access-token',
    refresh_token: 'demo-refresh-token',
    token_type: 'bearer',
    expires_in: 3600,
    farmer: {
      id: 'demo-farmer',
      name: 'Demo Farmer',
      email: 'demo@krishimitra.ai',
      phone: '9876543210',
      role: 'farmer',
      preferred_language: 'en',
      location: {
        latitude: 20.5937,
        longitude: 78.9629,
        state: 'Odisha',
        district: 'Cuttack',
        village: 'Demo Village',
        pincode: '753001'
      },
      total_land_hectares: 2.5,
      farming_practice: 'organic',
      plots: [],
      profile_complete: true,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    }
  }
}

export function getFallbackChatReply(message) {
  const text = String(message || '').toLowerCase()
  if (text.includes('disease') || text.includes('yellow') || text.includes('rice')) {
    return 'Yellowing rice leaves can indicate nitrogen deficiency, water stress, or a disease like bacterial leaf blight. Please inspect the lower leaves, check moisture, and confirm the pattern before applying treatment.'
  }
  if (text.includes('market') || text.includes('price')) {
    return 'Market prices vary by mandi, crop, and season. Compare local mandis before selling and check the latest MSP trends for better timing.'
  }
  if (text.includes('scheme') || text.includes('kisan')) {
    return 'You may be eligible for central and state farmer support schemes. Review your land records, Aadhaar linkage, and crop details before applying.'
  }
  return 'I can help with crop choice, disease checks, weather planning, soil care, market timing, and government schemes. Ask a specific farming question to get started.'
}
