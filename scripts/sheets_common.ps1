# Shared by 12_year_sheets_excel.ps1 and 14_refresh_book.ps1 (dot-sourced).
$numeric = @('Rõngakood:numbrid *', 'Asukoht laiuskraad *', 'Asukoht pikkuskraad *', 'Mass', 'Tiiva pikkus')

function Read-Tsv([string]$path) {
    $lines = [System.IO.File]::ReadAllLines($path, [System.Text.Encoding]::UTF8)
    # always a list of row arrays, also when the file has only the header row
    $rows = New-Object System.Collections.Generic.List[object]
    foreach ($l in $lines) { if ($l -ne '') { $rows.Add([string[]]$l.Split([char]9)) } }
    , $rows.ToArray()
}

# rows[0] = header (column names decide which columns are numbers when $typed);
# rows 1.. are written from $startRow on
function Write-Block($ws, $rows, [int]$startRow, [bool]$typed) {
    $header = $rows[0]; $n = $rows.Count; $m = $header.Count
    if ($n -le 1) { return }
    $arr = New-Object 'object[,]' ($n - 1), $m
    for ($i = 1; $i -lt $n; $i++) {
        for ($j = 0; $j -lt $m; $j++) {
            $v = if ($j -lt $rows[$i].Count) { $rows[$i][$j] } else { '' }
            $d = 0.0
            if ($typed -and $numeric -contains $header[$j] -and
                [double]::TryParse($v, [System.Globalization.NumberStyles]::Float,
                                   [System.Globalization.CultureInfo]::InvariantCulture, [ref]$d)) {
                $arr[($i - 1), $j] = $d
            } else { $arr[($i - 1), $j] = [string]$v }
        }
    }
    # text format first so that dates and codes stay text, numbers stay numbers
    for ($j = 0; $j -lt $m; $j++) {
        $col = $ws.Range($ws.Cells($startRow, $j + 1), $ws.Cells($startRow + $n - 2, $j + 1))
        if (-not ($typed -and $numeric -contains $header[$j])) { $col.NumberFormat = '@' }
    }
    $ws.Range($ws.Cells($startRow, 1), $ws.Cells($startRow + $n - 2, $m)).Value2 = $arr
}
