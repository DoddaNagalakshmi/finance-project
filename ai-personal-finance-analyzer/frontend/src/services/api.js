const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000'

async function request(path, options = {}) {
  const token = localStorage.getItem('finance_token')
  const headers = { ...(options.body instanceof FormData ? {} : { 'Content-Type': 'application/json' }), ...(options.headers || {}) }
  if (token) headers.Authorization = `Bearer ${token}`
  const response = await fetch(`${API_URL}${path}`, { ...options, headers })
  const data = await response.json().catch(() => ({ message: 'Invalid server response' }))
  if (response.status === 401 && token) {
    localStorage.removeItem('finance_token')
    window.dispatchEvent(new Event('finance:unauthorized'))
    throw new Error('Your session expired. Please sign in again.')
  }
  if (!response.ok) throw new Error(data.message || data.error || data.msg || `Request failed (${response.status})`)
  return data
}

export const api = {
  get: (path) => request(path),
  post: (path, body) => request(path, { method: 'POST', body: JSON.stringify(body) }),
  put: (path, body) => request(path, { method: 'PUT', body: JSON.stringify(body) }),
  delete: (path) => request(path, { method: 'DELETE' }),
  download: async (path) => {
    const token = localStorage.getItem('finance_token')
    const response = await fetch(`${API_URL}${path}`, { headers: token ? { Authorization: `Bearer ${token}` } : {} })
    if (!response.ok) throw new Error('Unable to download report')
    return response.blob()
  }
}
