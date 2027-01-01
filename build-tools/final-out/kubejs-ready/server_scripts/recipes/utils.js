function format_item(item) {
  let count = 1
  let chance = null

  const chanceMatch = item.match(/^(\d+(?:\.\d+)?)% /)
  if (chanceMatch) {
    chance = parseFloat(chanceMatch[1]) / 100
    item = item.replace(/^(\d+(?:\.\d+)?)% /, "")
  }

  if (item.match(/^(\d+)x /)) {
    count = parseInt(item.match(/^(\d+)x /)[1])
    item = item.replace(/^(\d+)x /, "")
  }

  if (item.startsWith('#')) {
    item = { 
      tag: item.substring(1)
    }
  } else {
    item = { 
      item: item
    }
  }

  if (chance !== null) {
    item['chance'] = chance
  }

  if (count > 1) {
    item['count'] = count
  }

  return item
}