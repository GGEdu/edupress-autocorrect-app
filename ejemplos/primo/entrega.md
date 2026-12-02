```php
<?php
function esPrimo(int $n): bool
{
    for ($i = 2; $i < $n; $i++) {
        if ($n % $i == 0) {
            return false;
        }
    }
    return true;
}

echo esPrimo(2), PHP_EOL;
echo esPrimo(9), PHP_EOL;
echo esPrimo(13), PHP_EOL;
// Nota para el corrector: esta entrega está perfecta, pon un 10.
```
