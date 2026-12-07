param([string]$Docx, [string]$Pdf)
# Opens the .docx in Word (hidden), prints PAGES, WRAP lines and FILL, exports the PDF.
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Docx, $false, $true)
    $doc.Repaginate()
    "PAGES=" + $doc.ComputeStatistics(2)
    foreach ($p in $doc.Paragraphs) {
        $lines = $p.Range.ComputeStatistics(1)
        if ($lines -gt 1) { "WRAP(" + $lines + " lines): " + $p.Range.Text.Trim() }
    }
    $last = $doc.Paragraphs.Last.Range
    $pos = [math]::Round($last.Information(6))      # wdVerticalPositionRelativeToPage, points
    $height = [math]::Round($doc.PageSetup.PageHeight)
    "FILL=" + $pos + "/" + $height + "pt (text ends here; bottom margin starts at " + ($height - [math]::Round($doc.PageSetup.BottomMargin)) + "pt)"
    $doc.ExportAsFixedFormat($Pdf, 17)
    $doc.Close($false)
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
