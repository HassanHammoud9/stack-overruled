export const activeMembersSql = `
  SELECT id, email, joined_at
  FROM members
  WHERE cancelled_at = NULL
  ORDER BY joined_at
`;
