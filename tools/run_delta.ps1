# เทียบสิ่งที่เปลี่ยนตั้งแต่รอบก่อน (ไม่ใช้ AI) แล้วถ้ามีช่องเปลี่ยนและสั่ง -Ai จะเรียก Claude Code ตรวจซ้ำเฉพาะช่องนั้น
# ใช้: powershell -File tools\run_delta.ps1 [-Ai]   (ก่อนรัน: ล็อกอิน AFS เอง ส่งออกยอดดิบใหม่ไว้ใน D:\OneDrive\AI\AFS และดึงไฟล์แนบใหม่ลง D:\AFS_ไฟล์เอกสารตรวจ)
param([switch]$Ai)
Set-Location D:\Github\AFS-Audit-Rh1
$env:PYTHONIOENCODING='utf-8'
python tools\delta.py
$n = (Get-Content out\delta_report.json -Raw | ConvertFrom-Json | Get-Member -MemberType NoteProperty).Count
Write-Host "ช่องที่เปลี่ยน: $n"
if ($Ai -and $n -gt 0) { claude -p (Get-Content tools\recheck_prompt.md -Raw -Encoding UTF8) --permission-mode acceptEdits }
