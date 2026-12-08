# Pour the TSVs of scripts/12_year_sheets.py into a copy of the import template
# xlsx (raw/template/Rongastusaruande_pohi_20260921.xlsx, all helper sheets and
# validations kept) and save data/out/sheets/<year>/Vaibla_tabel_<year>.xlsx
# for upload to Drive (converted to Google Sheets). LOG §26.
# Usage (PowerShell, Excel installed):  .\scripts\12_year_sheets_excel.ps1 1987 1988 ...
param([Parameter(ValueFromRemainingArguments = $true)][int[]]$Years)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$template = Join-Path $root 'raw\template\Rongastusaruande_pohi_20260921.xlsx'
. (Join-Path $PSScriptRoot 'sheets_common.ps1')   # Read-Tsv, Write-Block

$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false
$xl.AutomationSecurity = 3   # macros off
try {
    foreach ($y in $Years) {
        $dir = Join-Path $root "data\out\sheets\$y"
        $out = Join-Path $dir "Vaibla_tabel_$y.xlsx"
        if (Test-Path $out) { Remove-Item $out -Confirm:$false }
        $wb = $xl.Workbooks.Open($template, 0, $true)
        Write-Block $wb.Worksheets.Item('Rõngastused') (Read-Tsv "$dir\rongastused.tsv") 2 $true
        Write-Block $wb.Worksheets.Item('Korduspüügid') (Read-Tsv "$dir\korduspyygid.tsv") 2 $true
        $after = $wb.Worksheets.Item('Korduspüügid')
        # Koond: inputs from Koond + COUNTIF formulas over the Rõngastused sheet
        $k = $wb.Worksheets.Add([Type]::Missing, $after); $k.Name = 'Koond'
        $rows = Read-Tsv "$dir\koond.tsv"
        $k.Range('A1:F1').Value2 = [object[]]($rows[0] + @('Andmetes', 'Vahe'))
        Write-Block $k $rows 2 $false
        $last = $rows.Count
        for ($i = 2; $i -le $last; $i++) {
            $k.Cells($i, 4).NumberFormat = '0'; $k.Cells($i, 4).Value2 = [double]$rows[$i - 1][3]
            $k.Cells($i, 5).Formula = "=COUNTIF('Rõngastused'!E:E,C$i)"
            $k.Cells($i, 6).Formula = "=E$i-D$i"
        }
        $t = $last + 1
        $k.Cells($t, 1).Value2 = 'KOKKU'
        $k.Cells($t, 4).Formula = "=SUM(D2:D$last)"
        $k.Cells($t, 5).Formula = "=COUNTA('Rõngastused'!E:E)-1"
        $k.Cells($t, 6).Formula = "=E$t-D$t"
        $k.Rows(1).Font.Bold = $true; $k.Rows($t).Font.Bold = $true
        $dp = $wb.Worksheets.Add([Type]::Missing, $after); $dp.Name = 'DailyPivot'
        $info = $wb.Worksheets.Add($wb.Worksheets.Item(1)); $info.Name = 'Info'
        $rows = Read-Tsv "$dir\info.tsv"
        Write-Block $info (@(, @('', '')) + $rows) 1 $false
        $info.Columns(1).ColumnWidth = 30; $info.Columns(2).ColumnWidth = 150
        $info.Columns(2).WrapText = $true; $info.Rows(1).Font.Bold = $true
        $info.Range("A1:A$($rows.Count)").Font.Bold = $true
        $wb.Worksheets.Item('Rõngastused').Activate()
        $wb.SaveAs($out, 51)
        $wb.Close($false)
        Write-Output "$y -> $out ($([math]::Round((Get-Item $out).Length / 1KB)) KB)"
    }
} finally {
    $xl.Quit(); [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
}
