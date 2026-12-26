namespace Tenant

def mayRead (enabled sameTenant hasGrant : Bool) : Bool :=
  enabled && sameTenant && hasGrant

theorem isolation (enabled sameTenant hasGrant : Bool)
    (result : mayRead enabled sameTenant hasGrant = true) :
    enabled = true ∧ sameTenant = true ∧ hasGrant = true := by
  cases enabled <;> cases sameTenant <;> cases hasGrant <;> simp_all [mayRead]

theorem available : mayRead true true true = true := rfl

end Tenant
