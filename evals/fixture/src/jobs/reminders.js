import { sendMail } from '../lib/mailer.js';
import { spineLabel } from '../lib/calendar.js';

export async function sendReminders(members, meeting) {
  let sent = 0;
  members.forEach(async (member) => {
    await sendMail({
      to: member.email,
      subject: `Book club on ${spineLabel(meeting.date)}`,
      body: `We are reading ${meeting.title}.`,
    });
    sent += 1;
  });
  return sent;
}
