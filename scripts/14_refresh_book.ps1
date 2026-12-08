# Refresh workbook for updating the existing Drive sheets "Vaibla tabel <year>
# (ühtlustatud)" in place, so that their links stay the same (LOG §26.3, §27).
# One workbook, three tabs per year from the TSVs of scripts/12_year_sheets.py:
#   R<year> = Rõngastused, K<year> = Korduspüügid, I<year> = Info (header row kept).
# Upload it to Drive as a temporary Google Sheet, copy each tab into the year's
# sheet (copy_sheet_to_another_spreadsheet), paste values over the data
# (copyPaste PASTE_VALUES), delete the copied tab. DailyPivot/Koond formulas stay.
# Usage: .\scripts\14_refresh_book.ps1 <out.xlsx> 1987 1988 ...
param([Parameter(Mandatory = $true, Position = 0)][string]$Out,
      [Parameter(ValueFromRemainingArguments = $true)][int[]]$Years)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'sheets_common.ps1')
$root = Split-Path -Parent $PSScriptRoot
$Out = [System.IO.Path]::GetFullPath((Join-Path (Get-Location) $Out))
if (Test-Path $Out) { Remove-Item $Out -Confirm:$false }
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false
$xl.AutomationSecurity = 3
try {
    $wb = $xl.Workbooks.Add()
    $first = $wb.Worksheets.Item(1)
    foreach ($y in $Years) {
        $dir = Join-Path $root "data\out\sheets\$y"
        foreach ($t in @(@("R$y", 'rongastused.tsv', $true), @("K$y", 'korduspyygid.tsv', $true),
                         @("I$y", 'info.tsv', $false))) {
            $ws = $wb.Worksheets.Add([Type]::Missing, $wb.Worksheets.Item($wb.Worksheets.Count))
            $ws.Name = $t[0]
            $rows = Read-Tsv (Join-Path $dir $t[1])
            if ($t[2]) {
                $ws.Range($ws.Cells(1, 1), $ws.Cells(1, $rows[0].Count)).Value2 = [object[]]$rows[0]
                Write-Block $ws $rows 2 $true
            } else {
                Write-Block $ws (@(, @('', '')) + $rows) 1 $false
            }
            Write-Output ("{0}: {1} rows" -f $t[0], ($rows.Count - [int]$t[2]))
        }
    }
    $first.Delete()
    $wb.SaveAs($Out, 51); $wb.Close($false)
    Write-Output "$Out ($([math]::Round((Get-Item $Out).Length / 1KB)) KB)"
} finally {
    $xl.Quit(); [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
}
