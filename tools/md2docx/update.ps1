# Opens each generated .docx in Microsoft Word, fills in the table of contents and
# page numbers, and saves it. Run after `node md2docx.js`:
#   powershell -ExecutionPolicy Bypass -File update.ps1
# (Without this step Word asks to update the table of contents when the file is opened.)
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$files = @("docs\SRS.docx", "docs\TESTING_PROFILE.docx") | ForEach-Object { Join-Path $root $_ }
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  foreach ($f in $files) {
    $doc = $word.Documents.Open($f)
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    $doc.Save()
    Write-Output ("updated {0}: {1} pages, {2} tables, {3} pictures" -f (Split-Path $f -Leaf),
      $doc.ComputeStatistics(2), $doc.Tables.Count, $doc.InlineShapes.Count)
    $doc.Close()
  }
} finally { $word.Quit() }
