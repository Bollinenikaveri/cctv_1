# Shodan Search Query Examples for CCTV Devices

## 🔍 Working Query Examples

### Basic Searches (High Success Rate)

#### 1. Search by Country Only
```
Location: India
Vendor: (leave empty)
Model: (leave empty)

Generated Query: (port:554 OR port:37777 OR product:"DVR" OR product:"Network Camera" OR product:"IP Camera") country:IN
```

#### 2. Search by Vendor + Country
```
Location: United States
Vendor: Hikvision
Model: (leave empty)

Generated Query: product:"Hikvision" country:US
```

#### 3. Search by Vendor Only (Global)
```
Location: (leave empty)
Vendor: Dahua
Model: (leave empty)

Generated Query: product:"Dahua"
```

### Advanced Searches

#### 4. Specific Port + Country
```
Location: Japan
Vendor: (leave empty)
Model: (leave empty)
Port: 554 (from advanced filters)

Generated Query: (port:554 OR port:37777 OR product:"DVR" OR product:"Network Camera" OR product:"IP Camera") country:JP
Then filters: port:554
```

#### 5. Model Search (Tricky - Be Specific)
```
Location: (leave empty)
Vendor: Hikvision
Model: DS-2CD

Generated Query: product:"Hikvision" "DS-2CD"
```

**Note**: Model searches work best when combined with vendor to narrow results.

### ⚠️ Common Issues & Fixes

#### Issue 1: "Invalid search query"
**Cause**: Model name alone without vendor/country creates ambiguous query
**Fix**: Always add at least one of:
- Country/Location
- Vendor
- Port filter

**Bad Example:**
```
Model: DS-2CD2032 (only)
❌ Query: (port:554 OR port:37777 OR product:camera OR product:DVR) "DS-2CD2032"
```

**Good Example:**
```
Location: India
Model: DS-2CD2032
✓ Query: (port:554 OR port:37777 OR product:camera OR product:DVR) "DS-2CD2032" country:IN
```

#### Issue 2: "No results found"
**Cause**: Model name too specific or typo
**Fix**: 
- Use partial model names (e.g., "DS-2CD" instead of "DS-2CD2032-I")
- Try vendor search first, then check actual model names in results
- Search by product category instead

#### Issue 3: Search timeout
**Cause**: Too broad search (millions of results)
**Fix**:
- Add country filter
- Add vendor filter
- Reduce max_results to 50-100
- Use advanced filters (port, severity)

### 🎯 Recommended Search Strategies

#### Strategy 1: Country-First Approach
1. Start with country: `Location: Singapore`
2. Check results and common vendors
3. Refine with vendor: `Vendor: Hikvision`
4. Narrow by severity: `Severity: critical`

#### Strategy 2: Vendor-First Approach
1. Start with vendor: `Vendor: Dahua`
2. Add region: `Location: Europe` (if supported) or specific country
3. Filter by port: `Port: 37777` (Dahua DVR port)
4. Export and analyze

#### Strategy 3: Port-Based Hunting
1. Start with vulnerable port: `Location: India, Port: 23` (Telnet)
2. Check for CCTV devices in results
3. Add severity filter: `Severity: critical`
4. Focus on high-risk devices

### 📊 Shodan Query Syntax Reference

#### Valid Operators
- `country:US` - Country code (2 letters)
- `port:554` - Specific port
- `product:"Hikvision"` - Product name (exact match)
- `"DS-2CD"` - Text search (anywhere in banner)
- `OR` - Logical OR (must be uppercase)
- `AND` - Logical AND (implicit with spaces)

#### Query Examples for Dashboard

**Example 1: All RTSP devices in India**
```
Location: India
Port: 554
Max Results: 100

Actual Query: (port:554 OR port:37777 OR product:"DVR" OR product:"Network Camera" OR product:"IP Camera") country:IN
Post-filter: port == 554
```

**Example 2: Hikvision cameras globally with critical vulns**
```
Vendor: Hikvision
Severity: critical
Max Results: 200

Query: product:"Hikvision"
Post-filter: severity == "critical"
```

**Example 3: Specific model in US**
```
Location: US
Vendor: Hikvision
Model: DS-2CD

Query: product:"Hikvision" "DS-2CD" country:US
```

### 💡 Pro Tips

1. **Start Broad, Narrow Down**: Begin with country/vendor, then add model
2. **Use Vendor Dropdown**: Predefined vendors work better than free text
3. **Partial Model Names**: "DS-2CD" finds more than "DS-2CD2032-I"
4. **Check Results First**: See what models exist before searching specific ones
5. **Combine Filters**: Location + Vendor + Port = best results
6. **Watch API Credits**: Free Shodan = 100 results/month, use wisely
7. **Export Early**: Download CSV before trying new searches
8. **Severity Filters**: Applied after Shodan search (client-side filter)

### 🔧 Troubleshooting Queries

If you get "Invalid search query" error, try these valid alternatives:

**Instead of:**
```
Model: DS-2CD2032 (alone)
```

**Try:**
```
Option 1: Location: India, Model: DS-2CD2032
Option 2: Vendor: Hikvision, Model: DS-2CD
Option 3: Location: India, Vendor: Hikvision
```

### 📖 Quick Reference

| Search Goal | Location | Vendor | Model | Port | Works? |
|-------------|----------|--------|-------|------|--------|
| All devices in country | India | - | - | - | ✅ Yes |
| Vendor globally | - | Hikvision | - | - | ✅ Yes |
| Vendor in country | Singapore | Dahua | - | - | ✅ Yes |
| Specific port in country | Japan | - | - | 554 | ✅ Yes |
| Model alone | - | - | DS-2CD | - | ⚠️ Risky |
| Model + Country | India | - | DS-2CD | - | ✅ Yes |
| Model + Vendor | - | Hikvision | DS-2CD | - | ✅ Yes |
| All filters | US | Hikvision | DS-2CD | 554 | ✅ Best |

### 🌍 Country Codes Quick Reference

| Country | Code | Country | Code |
|---------|------|---------|------|
| India | IN | United States | US |
| China | CN | United Kingdom | GB |
| Japan | JP | Germany | DE |
| Singapore | SG | France | FR |
| South Korea | KR | Italy | IT |
| Malaysia | MY | Spain | ES |
| Thailand | TH | Canada | CA |
| Indonesia | ID | Australia | AU |
| Vietnam | VN | Brazil | BR |
| Philippines | PH | Russia | RU |

Full list in `utils/country_codes.py`

### 🎓 Example Session

**Goal**: Find vulnerable Hikvision cameras in India

**Step 1**: Broad search
```
Location: India
Vendor: Hikvision
→ Click Search
→ Result: 847 devices found
```

**Step 2**: Add severity filter
```
Severity: critical
→ Result: 124 critical devices
```

**Step 3**: Filter by RTSP
```
Port: 554
→ Result: 89 critical RTSP devices
```

**Step 4**: Export
```
→ Click "Download Device List (CSV)"
→ Save for reporting
```

**Step 5**: Check specific model
```
Model: DS-2CD
→ Result: 34 devices of DS-2CD series
→ View map markers
→ Click for CVE details
```

---

*This guide helps you construct valid Shodan queries through the dashboard interface.*
*Last Updated: November 30, 2025*
