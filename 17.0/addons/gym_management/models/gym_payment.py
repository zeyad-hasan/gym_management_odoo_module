from odoo import fields,models,api


class GymPayment(models.Model):
    _name='gym.payment'
    _description= 'gym payment'

    member_id = fields.Many2one('gym.member', string='Gym Member',required=True)
    plan_id = fields.Many2one('membership.plan', string='Plan',compute="_compute_plan_id" ,store=True ,readonly=False , precompute=True,required=True)
    currency_id = fields.Many2one('res.currency', string='Currency',default=lambda self: self.env.company.currency_id)
    amount = fields.Monetary(string='Amount',currency_field='currency_id' ,compute="_compute_amount",store=True ,readonly=False , precompute=True,required=True )
    payment_date = fields.Date(string='Payment Date', default=fields.Date.context_today)
    membership_start_date = fields.Date(string='Start Date', default=fields.Date.context_today)
    method = fields.Selection([
        ('cash', 'Cash'),
        ('card', 'Card'),
        ('transfer', 'Transfer'),
    ], string='Method', default='cash')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('posted', 'posted'),
        ('cancled', 'Cancled')
    ], string='State',default='draft')

    note = fields.Text(string='Notes')

    def action_draft(self):
        for rec in self:
            rec.state='draft'

    def action_posted(self):
        for rec in self:
            rec.state='posted'

    def action_cancled(self):
        for rec in self:
            rec.state='cancled'

    @api.depends("member_id")
    def _compute_plan_id(self):
        for rec in self:
            if not rec.plan_id and rec.member_id:
                rec.plan_id= rec.member_id.membership_plan_id
            elif not rec.member_id:
                rec.plan_id = False

    @api.depends("plan_id")
    def _compute_amount(self):
        for rec in self:
            if not rec.amount and rec.plan_id:
                rec.amount= rec.plan_id.price
            elif not rec.plan_id:
                rec.amount=0.0
