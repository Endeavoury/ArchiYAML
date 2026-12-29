# Keep only public release metadata and successfully uploaded files.
add | map(select(.draft == false) | {
  key: .tag_name,
  value: {
    date: .published_at[:10],
    prerelease,
    files: (.assets | map(select(.state == "uploaded") | {key: .name, value: .size}) | from_entries)
  }
}) | from_entries
