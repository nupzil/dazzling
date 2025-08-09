export function toggleSelected(value: string, selected: string[]): string[] {
  return selected.includes(value) ? selected.filter((r) => r !== value) : [...selected, value];
}
