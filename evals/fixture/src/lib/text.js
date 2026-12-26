export function clip(text, max) {
  return text.length <= max ? text : `${text.slice(0, max - 1)}…`;
}

export function initials(name) {
  return name.split(' ').map((part) => part[0]).join('').toUpperCase();
}
