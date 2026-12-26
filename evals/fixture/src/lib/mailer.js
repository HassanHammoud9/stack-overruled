export async function sendMail({ to, subject, body }) {
  const response = await fetch('https://mail.paperclub.invalid/v1/send', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ to, subject, body }),
  });
  if (!response.ok) throw new Error(`mail failed: ${response.status}`);
}
