description = """
# Data Dictionary Metadata for `stock_cust_owned`
# 
# Each entry below defines a field in the table. For each field:
# - description: Human-readable explanation of its purpose.
# - data_type: Base type (STRING, INTEGER, DECIMAL, etc.).
# - pattern: Optional regex or format hint.
# - nullable: true/false.
# - unit: Measurement unit if applicable.
# - allowed_values: Enum list or range of valid values.
# - operations: Allowed actions (filter, group_by, distinct, sum, avg).
# - business_rule: Any special rule (pre-calculated, unique, non-negative).
# - reference: Related table or column reference.
#
# LLM should parse this metadata and use it to generate
# correct SQL or data queries without further examples.
#
acctNo:
  description: "Số tài khoản"
  data_type: "STRING"
  pattern: null
  nullable: false
  unit: null
  allowed_values: null
  operations: ["filter", "group_by"]
  business_rule: null
  reference: null

custId:
  description: "Mã khách hàng, định danh duy nhất"
  data_type: "STRING"
  pattern: null
  nullable: false
  unit: null
  allowed_values: null
  operations: ["filter", "group_by"]
  business_rule: "Unique per customer"
  reference: null

symbol:
  description: "Mã chứng khoán, 3 ký tự in hoa"
  data_type: "STRING"
  pattern: "^[A-Z]{3}$"
  nullable: false
  unit: null
  allowed_values: null
  operations: ["filter", "group_by", "distinct"]
  business_rule: null
  reference: "stocks(symbol)"

sector:
  description: "Ngành chứng khoán, dùng tính tỷ trọng = tổng giá trị ngành / tổng giá trị danh mục"
  data_type: "STRING"
  pattern: null
  nullable: false
  unit: null
  allowed_values: ["Chứng khoán", "Ngân hàng", "Bất động sản", "..."]
  operations: ["filter", "group_by"]
  business_rule: "Tỷ trọng theo ngành"
  reference: null


"""
