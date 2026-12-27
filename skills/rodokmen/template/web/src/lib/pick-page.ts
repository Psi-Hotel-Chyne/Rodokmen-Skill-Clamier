/** The page of the name typed in the form. Two villages can share a name: the page the form was opened from wins,
 *  otherwise an ambiguous name picks no page. */
export function pickPage(known: [label: string, path: string][], typed: string, from: string): string {
  const paths = known.filter(([label]) => label === typed).map(([, path]) => path);
  return from && paths.includes(from) ? from : paths.length === 1 ? paths[0] : '';
}
