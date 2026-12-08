# Exporta docs/apresentacao_executiva.pptx para PDF usando o PowerPoint instalado (Windows).
# Uso: powershell -ExecutionPolicy Bypass -File scripts/exportar_pdf.ps1
$raiz = Split-Path -Parent $PSScriptRoot
$pptx = Join-Path $raiz "docs\apresentacao_executiva.pptx"
$pdf  = Join-Path $raiz "docs\apresentacao_executiva.pdf"
$app = New-Object -ComObject PowerPoint.Application
$doc = $app.Presentations.Open($pptx, $true, $false, $false)
$doc.SaveAs($pdf, 32)   # 32 = ppSaveAsPDF
$doc.Close()
$app.Quit()
Write-Output "PDF: $pdf"
