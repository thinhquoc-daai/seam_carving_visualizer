param([string]$SourcePath = (Join-Path $PSScriptRoot '../../docs/report/report.docx'), [string]$PdfPath = (Join-Path $PSScriptRoot '../../docs/report/report.pdf'))
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $SourcePath)) {
    $packagedSource = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../../../Report/report.docx'))
    if (Test-Path -LiteralPath $packagedSource) {
        $SourcePath = $packagedSource
        $PdfPath = [IO.Path]::ChangeExtension($packagedSource, '.pdf')
    }
}
$resolvedReport = (Resolve-Path -LiteralPath $SourcePath).Path
$resolvedPdf = [System.IO.Path]::GetFullPath($PdfPath)
$reportWord = New-Object -ComObject Word.Application
$reportDoc = $null
try {
    $reportWord.Visible = $false
    $reportWord.DisplayAlerts = 0
    $reportDoc = $reportWord.Documents.Open($resolvedReport, $false, $false)
    $reportDoc.Styles.Item(-63).ParagraphFormat.Borders.Enable = 0
    $reportDoc.Repaginate()
    foreach ($toc in $reportDoc.TablesOfContents) { $toc.Update() }
    $reportDoc.Fields.Update() | Out-Null
    $reportDoc.Repaginate()
    foreach ($toc in $reportDoc.TablesOfContents) { $toc.UpdatePageNumbers() }
    $reportDoc.Save()
    $reportDoc.ExportAsFixedFormat($resolvedPdf, 17)
    Write-Output ('Pages: {0}' -f $reportDoc.ComputeStatistics(2))
} finally {
    if ($null -ne $reportDoc) { $reportDoc.Close(0); [System.Runtime.InteropServices.Marshal]::ReleaseComObject($reportDoc) | Out-Null }
    $reportWord.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($reportWord) | Out-Null
}
