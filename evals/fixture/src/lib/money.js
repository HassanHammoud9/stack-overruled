export const totalCents = (items) => items.reduce((sum, item) => sum + item.cents, 0);
