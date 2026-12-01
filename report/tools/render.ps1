param($docx, $pdf)
# Exports a .docx to PDF with Microsoft Word (used to check layout and to find heading page numbers).
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$d = $w.Documents.Open($docx, $false, $true)
$d.ExportAsFixedFormat($pdf, 17)
"pages: " + $d.ComputeStatistics(2)
$d.Close($false)
$w.Quit()
