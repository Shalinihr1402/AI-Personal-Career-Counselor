$docx = "C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\docs\AI_Career_Counselor_Architecture.docx"
$pdfDoc = "C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\docs\AI_Career_Counselor_Architecture.pdf"
$pdfDownload = "C:\Users\ABHISHEK\Downloads\AI_Career_Counselor_Architecture.pdf"

try {
    Write-Host "Initializing Word COM object..."
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    Write-Host "Opening document: $docx"
    $doc = $word.Documents.Open($docx)
    Write-Host "Exporting to PDF: $pdfDoc"
    $doc.SaveAs([ref]$pdfDoc, [ref]17) # 17 = wdFormatPDF
    $doc.Close()
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
    
    Write-Host "Copying to Downloads folder: $pdfDownload"
    Copy-Item -Path $pdfDoc -Destination $pdfDownload -Force
    Write-Host "SUCCESS: PDF generated and saved in Downloads!"
} catch {
    Write-Host "ERROR: $_"
}
