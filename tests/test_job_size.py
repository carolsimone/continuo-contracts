import re

import pytest

from continuo_contracts.errors import ContractsError, JobSizeError
from continuo_contracts.job_size import cpu_millicores, memory_bytes


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("64Mi", 67_108_864),
        ("512Mi", 536_870_912),
        ("1Gi", 1_073_741_824),
        ("8Gi", 8_589_934_592),
        ("1536Mi", 1_610_612_736),
        ("1024Gi", 1_099_511_627_776),
        ("1048576Mi", 1_099_511_627_776),
    ],
)
def test_memory_is_read_in_bytes(value, expected):
    assert memory_bytes(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "63Mi",
        "0Gi",
        "1025Gi",
        "1048577Mi",
        "9" * 5000 + "Gi",
        "1Ti",
        "8G",
        "8GB",
        "8gi",
        "1.5Gi",
        "-1Gi",
        "+1Gi",
        " 8Gi",
        "8 Gi",
        "8Gi\n",
        "٨Gi",
        "Gi",
        "",
        "8589934592",
        8589934592,
        8,
        1.5,
        True,
        None,
        ["8Gi"],
        {"limit": "8Gi"},
    ],
)
def test_any_other_memory_is_refused(value):
    with pytest.raises(JobSizeError) as caught:
        memory_bytes(value)
    assert str(caught.value) == (
        "must be a whole number of Mi or Gi from 64Mi to 1Ti (1024Gi), such as 8Gi"
    )


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("50m", 50),
        ("500m", 500),
        ("64000m", 64_000),
        (1, 1_000),
        (2, 2_000),
        (64, 64_000),
        (0.05, 50),
        (0.5, 500),
        (1.25, 1_250),
        (2.0, 2_000),
        (0.29, 290),
        ("2", 2_000),
        ("0.5", 500),
        ("0.125", 125),
        ("64.000", 64_000),
    ],
)
def test_cpu_is_read_in_thousandths_of_a_core(value, expected):
    assert cpu_millicores(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "49m",
        0.049,
        "0.049",
        0,
        "0",
        65,
        "64001m",
        64.001,
        -1,
        "-1",
        "9" * 5000,
        "9" * 5000 + "m",
        pytest.param(10**5000, id="a number of 5001 digits"),
        0.0625001,
        "0.0625",
        1e-05,
        1e300,
        float("nan"),
        float("inf"),
        "0.5m",
        ".5",
        "1.",
        "2 cores",
        " 2",
        "2\n",
        "٢",
        "m",
        "",
        True,
        False,
        None,
        [2],
        {"cpu": 2},
    ],
)
def test_any_other_cpu_is_refused(value):
    with pytest.raises(JobSizeError) as caught:
        cpu_millicores(value)
    assert str(caught.value) == (
        "must be a number of cores with at most three decimals, or thousandths of a core such as "
        "500m, from 50m to 64 cores"
    )


def test_a_job_size_error_is_an_error_of_the_package():
    assert issubclass(JobSizeError, ContractsError)
    assert re.match(
        "must be", str(pytest.raises(JobSizeError, memory_bytes, 1).value)
    )
