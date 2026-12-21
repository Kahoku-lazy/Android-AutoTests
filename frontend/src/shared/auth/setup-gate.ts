export function guestRedirectTarget(path: string, needsSetup: boolean): true | string {
  if (needsSetup) return path === "/setup" ? true : "/setup"
  if (path === "/setup") return "/login"
  if (path !== "/login") return "/login"
  return true
}

export function signedInRedirectTarget(path: string): true | string {
  return path === "/login" || path === "/setup" ? "/dashboard" : true
}
