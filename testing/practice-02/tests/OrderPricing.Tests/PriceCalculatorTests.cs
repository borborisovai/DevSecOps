using Microsoft.VisualStudio.TestTools.UnitTesting;
using OrderPricing;

namespace OrderPricing.Tests;

[TestClass]
public class PriceCalculatorTests
{
    [TestMethod]
    public void RegularOrder_1000WithoutLoyalty_TotalIs1300()
    {
        // Демонстрационный тест из стартового проекта: проверка работоспособности.
        decimal subtotal = 1000m;
        decimal expected = 1300m;

        decimal actual = PriceCalculator.CalculateTotal(subtotal, false, false);

        Assert.AreEqual(expected, actual);
    }

    [TestMethod]
    public void LoyaltyCard_1000_RegularDelivery_TotalIs1200()
    {
        // R3 + R4: карта даёт 10%, обычная доставка 300 рублей не отменяется.
        // 1000 * 0.9 = 900; 900 + 300 = 1200.
        decimal actual = PriceCalculator.CalculateTotal(1000m, true, false);

        Assert.AreEqual(1200m, actual);
    }

    [TestMethod]
    public void ZeroSubtotal_RegularDelivery_IsNotCancelled()
    {
        // R4: при нулевой сумме доставка не отменяется.
        // 0 + 300 = 300.
        decimal actual = PriceCalculator.CalculateTotal(0m, false, false);

        Assert.AreEqual(300m, actual);
    }

    [TestMethod]
    public void ZeroSubtotal_ExpressDelivery_IsStill500()
    {
        // R5: экспресс-доставка всегда 500 рублей, в том числе при нулевой сумме.
        decimal actual = PriceCalculator.CalculateTotal(0m, false, true);

        Assert.AreEqual(500m, actual);
    }

    [TestMethod]
    public void JustBelowAmountThreshold_NoAmountDiscount()
    {
        // R2: ниже порога 5000 скидки по сумме нет.
        // 4999.99 без скидки; доставка бесплатна (сумма не меньше 4000).
        decimal actual = PriceCalculator.CalculateTotal(4999.99m, false, false);

        Assert.AreEqual(4999.99m, actual);
    }

    [TestMethod]
    public void AtAmountThreshold_AmountDiscountApplies()
    {
        // R2: скидка 5% действует от 5000 включительно.
        // 5000 * 0.95 = 4750; доставка бесплатна; 4750 + 0 = 4750.
        decimal actual = PriceCalculator.CalculateTotal(5000m, false, false);

        Assert.AreEqual(4750m, actual);
    }

    [TestMethod]
    public void JustAboveAmountThreshold_AmountDiscountApplies()
    {
        // R2: соседнее значение выше порога.
        // 5000.01 * 0.95 = 4750.0095 -> округление до двух знаков = 4750.01.
        decimal actual = PriceCalculator.CalculateTotal(5000.01m, false, false);

        Assert.AreEqual(4750.01m, actual);
    }

    [TestMethod]
    public void LoyaltyAndAmountDiscount_OnlyLargerDiscountApplied()
    {
        // R3: подходят обе скидки, применяется только большая, скидки не складываются.
        // 6000 * 0.9 = 5400; доставка бесплатна; 5400 + 0 = 5400.
        decimal actual = PriceCalculator.CalculateTotal(6000m, true, false);

        Assert.AreEqual(5400m, actual);
    }

    [TestMethod]
    public void LoyaltyBelowAmountThreshold_OnlyTenPercentApplied()
    {
        // R3 + R4: карта без скидки по сумме; доставка 300 рублей.
        // 3000 * 0.9 = 2700; 2700 + 300 = 3000.
        decimal actual = PriceCalculator.CalculateTotal(3000m, true, false);

        Assert.AreEqual(3000m, actual);
    }

    [TestMethod]
    public void FreeRegularDelivery_AtThreshold4000()
    {
        // R4: от 4000 включительно обычная доставка бесплатна.
        decimal actual = PriceCalculator.CalculateTotal(4000m, false, false);

        Assert.AreEqual(4000m, actual);
    }

    [TestMethod]
    public void RegularDelivery_JustBelowThreshold4000()
    {
        // R4: соседнее значение ниже порога, доставка 300 рублей.
        // 3999.99 + 300 = 4299.99.
        decimal actual = PriceCalculator.CalculateTotal(3999.99m, false, false);

        Assert.AreEqual(4299.99m, actual);
    }

    [TestMethod]
    public void DeliveryThreshold_IsBasedOnSubtotalBeforeDiscount()
    {
        // R4: порог бесплатной доставки определяется до скидки.
        // Сумма 4000 дает бесплатную доставку, хотя после скидки товаров всего 3600.
        // 4000 * 0.9 = 3600; 3600 + 0 = 3600.
        decimal actual = PriceCalculator.CalculateTotal(4000m, true, false);

        Assert.AreEqual(3600m, actual);
    }

    [TestMethod]
    public void ExpressDelivery_BelowFreeThreshold_IsAlways500()
    {
        // R5: экспресс-доставка 500 рублей вместо обычной.
        decimal actual = PriceCalculator.CalculateTotal(1000m, false, true);

        Assert.AreEqual(1500m, actual);
    }

    [TestMethod]
    public void ExpressDelivery_AtFreeThreshold_StillCosts500()
    {
        // R5: экспресс-доставка всегда 500 рублей, независимо от суммы и карты.
        // 4000 + 500 = 4500.
        decimal actual = PriceCalculator.CalculateTotal(4000m, false, true);

        Assert.AreEqual(4500m, actual);
    }

    [TestMethod]
    public void ExpressDelivery_WithLoyalty_DiscountAppliesToGoodsOnly()
    {
        // R5 + R6: скидка действует на товары, доставка остается 500 рублей.
        // 1000 * 0.9 = 900; 900 + 500 = 1400.
        decimal actual = PriceCalculator.CalculateTotal(1000m, true, true);

        Assert.AreEqual(1400m, actual);
    }

    [TestMethod]
    public void MaximumAllowedAmount_100000_IsAccepted()
    {
        // R1: верхняя граница диапазона допустима.
        // 100000 * 0.95 = 95000; доставка бесплатна; 95000 + 0 = 95000.
        decimal actual = PriceCalculator.CalculateTotal(100000m, false, false);

        Assert.AreEqual(95000m, actual);
    }

    [TestMethod]
    public void AmountAboveMaximum_ThrowsArgumentOutOfRange()
    {
        // R1: вне диапазона ожидается исключение.
        Assert.ThrowsException<ArgumentOutOfRangeException>(() =>
            PriceCalculator.CalculateTotal(100000.01m, false, false));
    }

    [TestMethod]
    public void NegativeAmount_ThrowsArgumentOutOfRange()
    {
        // R1: отрицательная сумма недопустима.
        Assert.ThrowsException<ArgumentOutOfRangeException>(() =>
            PriceCalculator.CalculateTotal(-0.01m, false, false));
    }

    [TestMethod]
    public void Rounding_MidpointRoundsAwayFromZero()
    {
        // R6: округление MidpointRounding.AwayFromZero.
        // 1000.05 * 0.9 = 900.045 -> 900.05; 900.05 + 300 = 1200.05.
        decimal actual = PriceCalculator.CalculateTotal(1000.05m, true, false);

        Assert.AreEqual(1200.05m, actual);
    }

    [TestMethod]
    public void Rounding_FractionalAmountKeepsTwoDecimals()
    {
        // R6: дробная сумма без карты, доставка 300 рублей.
        // 1234.56 + 300 = 1534.56.
        decimal actual = PriceCalculator.CalculateTotal(1234.56m, false, false);

        Assert.AreEqual(1534.56m, actual);
    }
}
