document$.subscribe(() => {
  document.querySelectorAll(".md-content .arithmatex").forEach((element) => {
    const source = element.textContent.trim()
    const displayMode = source.startsWith("\\[")
    if (!displayMode && !source.startsWith("\\(")) return
    katex.render(source.slice(2, -2), element, { displayMode, throwOnError: false })
  })
})
