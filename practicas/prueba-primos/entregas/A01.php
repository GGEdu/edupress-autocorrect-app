<?php
declare(strict_types=1);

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

foreach ([1, 2, 9, 13] as $numero) {
    echo $numero . ': ' . (esPrimo($numero) ? 'primo' : 'no primo') . PHP_EOL;
}
