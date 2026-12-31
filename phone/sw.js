'use strict'
// Wakes up when pc asks something, and shows it. The answer is given on the page: there the phone is open, and the whole question is to be seen
addEventListener('install', () => skipWaiting())
addEventListener('activate', e => e.waitUntil(clients.claim()))
addEventListener('push', e => {
  let n = {}; try { n = e.data.json().notification || {} } catch { }
  e.waitUntil(clients.matchAll({ type: 'window' }).then(all => // without a sound when the page is open: the question stands there already
    registration.showNotification(String(n.title || 'pc asks'), { body: String(n.body || ''), tag: String(n.tag || 'pc'), icon: 'icon-192.png', badge: 'badge.png', requireInteraction: true, silent: all.some(c => c.visibilityState == 'visible') })))
})
addEventListener('notificationclick', e => {
  e.notification.close()
  e.waitUntil(clients.matchAll({ type: 'window', includeUncontrolled: true }).then(all => { // always our own page, whatever the letter says
    const open = all.find(c => c.url.startsWith(registration.scope)); return open ? open.focus() : clients.openWindow(registration.scope)
  }))
})
