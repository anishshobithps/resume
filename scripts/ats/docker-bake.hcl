variable "CACHE" {
  default = ""
}

target "default" {
  matrix = {
    parser = ["text", "node", "gate", "pyresparser"]
  }
  name       = "ats-${parser}"
  context    = parser
  tags       = ["ats-bench-${parser}"]
  output     = ["type=docker"]
  cache-from = CACHE == "gha" ? ["type=gha,scope=ats-${parser}"] : []
  cache-to   = CACHE == "gha" ? ["type=gha,scope=ats-${parser},mode=max"] : []
}
