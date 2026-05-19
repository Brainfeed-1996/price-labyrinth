export const currency = (value: number): string => {
  return `$${value.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

export const percent = (value: number): string => {
  const formatted = Math.abs(value).toFixed(2)
  if (value >= 0) {
    return `+${formatted}%`
  }
  return `-${formatted}%`
}

export const duration = (ms: number): string => {
  return `${(ms / 1000).toFixed(2)}ms`
}

export const formatPercent = (value: number): { text: string; positive: boolean } => {
  return {
    text: percent(value),
    positive: value >= 0
  }
}