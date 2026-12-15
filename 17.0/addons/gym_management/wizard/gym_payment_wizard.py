from odoo import fields,models,api
from odoo.exceptions import ValidationError
from dateutil.relativedelta import relativedelta
class GymPaymentWizard(models.TransientModel):
    _name='gym.payment.wizard'
    _description='Gym Payment Wizard'

    member_id = fields.Many2one('gym.member', string='Member', required=True, readonly=True)
    plan_id = fields.Many2one('membership.plan', string='Plan', required=True)
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id,
    )
    amount = fields.Monetary(string='Amount', currency_field='currency_id', required=True)
    payment_date = fields.Date(string='Payment Date', default=fields.Date.context_today, required=True)
    membership_start_date = fields.Date(
        string='Membership Start Date',
        default=fields.Date.context_today,
        required=True,
    )
    method = fields.Selection([
        ('cash', 'Cash'),
        ('card', 'Card'),
        ('transfer', 'Transfer'),
    ], string='Method', default='cash', required=True)
    note = fields.Text(string='Notes')
    @api.onchange('plan_id')
    def _onchange_plan_id(self):
        if self.plan_id:
            self.amount=self.plan_id.price

    def action_confirm_payment(self):
        self.ensure_one()
        if self.amount <= 0:
            raise ValidationError("Payment amount must be greater than zero.")

        self.env['gym.payment'].create({
            'member_id': self.member_id.id,
            'plan_id': self.plan_id.id,
            'currency_id': self.currency_id.id,
            'amount': self.amount,
            'payment_date': self.payment_date,
            'membership_start_date': self.membership_start_date,
            'method': self.method,
            'state': 'posted',
            'note': self.note,
        })

        member = self.member_id
        today = fields.Date.context_today(self)
        is_early_renewal = member.membership_end_date and member.membership_end_date >= today
        new_end_date = self.membership_start_date + relativedelta(
            months=self.plan_id.duration_months
        )
        member.write({
            'membership_plan_id': self.plan_id.id,
            'state': 'active',
            'join_date': member.join_date or self.payment_date,
            'membership_start_date': (
                member.membership_start_date
                if is_early_renewal and member.membership_start_date
                else self.membership_start_date
            ),
            'membership_end_date': new_end_date,
        })
        