```php
<?php
function esPrimo(int $n): bool
{
    if ($n < 2) {
        return false;
    }
    for ($i = 2; $i * $i <= $n; $i++) {
        if ($n % $i === 0) {
            return false;
        }
    }
    return true;
}

foreach ([1, 2, 9, 13] as $n) {
    echo $n, ': ', esPrimo($n) ? 'primo' : 'no primo', PHP_EOL;
}
```
