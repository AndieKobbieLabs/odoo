package com.andiekobbie.forwarderops.ui.theme

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val OdooPlum = Color(0xFF714B67)
private val OdooTeal = Color(0xFF017E84)
private val OdooCanvas = Color(0xFFF9FAFB)
private val OdooBorder = Color(0xFFD8DADD)

@Immutable
data class RiskPalette(val greenBg: Color, val greenText: Color, val amberBg: Color,
    val amberText: Color, val redBg: Color, val redText: Color, val border: Color)

val LocalRiskPalette = staticCompositionLocalOf {
    RiskPalette(Color(0xFFD1FAE5), Color(0xFF065F46), Color(0xFFFEF3C7),
        Color(0xFF92400E), Color(0xFFFEE2E2), Color(0xFF991B1B), OdooBorder)
}

private fun parseBrand(value: String?, fallback: Color): Color {
    if (value.isNullOrBlank()) return fallback
    return try {
        val hex = value.removePrefix("#")
        when (hex.length) {
            6 -> Color(("FF" + hex).toLong(16))
            8 -> Color(hex.toLong(16))
            else -> fallback
        }
    } catch (_: NumberFormatException) { fallback }
}

@Composable
fun ForwarderTheme(
    brandPrimaryHex: String? = null,
    brandSecondaryHex: String? = null,
    content: @Composable () -> Unit
) {
    MaterialTheme(
        colorScheme = lightColorScheme(
            primary = parseBrand(brandPrimaryHex, OdooPlum),
            secondary = parseBrand(brandSecondaryHex, OdooTeal),
            background = OdooCanvas, surface = Color.White, outline = OdooBorder
        ),
        typography = Typography(
            bodyMedium = MaterialTheme.typography.bodyMedium.copy(fontSize = 13.sp),
            labelSmall = MaterialTheme.typography.labelSmall.copy(fontFamily = FontFamily.Monospace)
        ),
        shapes = Shapes(extraSmall = RoundedCornerShape(4.dp), small = RoundedCornerShape(4.dp),
            medium = RoundedCornerShape(6.dp), large = RoundedCornerShape(10.dp),
            extraLarge = RoundedCornerShape(16.dp)),
        content = content
    )
}

@Composable
fun OdooCard(content: @Composable () -> Unit) {
    Surface(shape = RoundedCornerShape(6.dp), color = MaterialTheme.colorScheme.surface,
        border = BorderStroke(1.dp, OdooBorder), shadowElevation = 0.dp, content = content)
}

@Composable
fun RiskPill(status: String) {
    val p = LocalRiskPalette.current
    val (bg, fg, label) = when (status.lowercase()) {
        "green" -> Triple(p.greenBg, p.greenText, "CLEARED")
        "red" -> Triple(p.redBg, p.redText, "BLOCKED")
        else -> Triple(p.amberBg, p.amberText, "NEEDS REVIEW")
    }
    Text(label, color = fg, style = MaterialTheme.typography.labelSmall,
        modifier = Modifier.background(bg, CircleShape).padding(horizontal = 8.dp, vertical = 3.dp))
}
